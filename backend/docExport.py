import re
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from backend.generatePage import replace_image_placeholders




#The user's edits are saved in the job folder beside output/, so exports use them instead of the generated page when they exist.
EDITED_DOCUMENT_NAME = "edited_document.html"


#Raised when the converter for a format is not installed on this machine
class ExportUnavailableError(RuntimeError):
    pass


#Find the document to export and the keyframe images it uses.
#Returns the generated page's file name, so downloads keep the same name, and the HTML to export, which includes the user's edits if there are any.
def _find_document(output_dir: Path) -> tuple[str, str, list[Path]]:
    html_file = sorted(output_dir.glob("*.html"))

    #Error handling
    if not html_file:
        raise FileNotFoundError("Generated HTML doc not found in directory")


    html_path = html_file[0]
    edited_path = output_dir.parent / EDITED_DOCUMENT_NAME
    html = (edited_path if edited_path.is_file() else html_path).read_text(encoding="utf-8")


    #Find all keyframe files in the HTML
    image_names = sorted(set(re.findall(
        r"""<img\b[^>]*\bsrc=["'](frame_\d+\.jpg)["']""",
        html,
        flags=re.IGNORECASE,
    )))

    #Check if all keyframe files exist in the output directory
    image_paths = [output_dir / name for name in image_names]

    for image_path in image_paths:
        if not image_path.exists():
            raise FileNotFoundError(f"Keyframe source image {image_path} not found in directory")

    return html_path.name, html, image_paths


#Compress HTML export and keyframes into a zip file
def html_export(output_dir: Path) -> bytes:
    html_name, html, image_paths = _find_document(output_dir)

    #Build zip file in memory to avoid duplicate temp files override popup
    zip_buffer = BytesIO()

    with ZipFile(zip_buffer, mode="w", compression=ZIP_DEFLATED) as zip_file:
        #Add HTML file to zip
        zip_file.writestr(html_name, html)

        #Add keyframe files to zip
        for image_path in image_paths:
            zip_file.write(image_path, arcname=image_path.name)

    #Return the compressed zip file as bytes
    return zip_buffer.getvalue()


#Convert the user's edited page back into Markdown and list the keyframes it uses.
#The generated page adds a "Technical Documentation" title that the original Markdown does not have, so it is left out.
def _edited_markdown(edited_path: Path, output_dir: Path) -> tuple[str, list[Path]]:
    #Imported here so the API still starts when markdownify is missing
    try:
        from markdownify import markdownify
    except ImportError as exc:
        raise ExportUnavailableError("Markdown export of edited documents is not available because markdownify is not installed on this server.") from exc

    html = edited_path.read_text(encoding="utf-8")
    body = re.search(r"<body\b[^>]*>(.*)</body>", html, flags=re.IGNORECASE | re.DOTALL)
    html = body.group(1) if body else html
    html = re.sub(r"""<h1\b[^>]*\bclass=["']title["'][^>]*>.*?</h1>""", "", html, count=1, flags=re.IGNORECASE | re.DOTALL)

    markdown_text = markdownify(html, heading_style="ATX", bullets="-").strip() + "\n"

    #Only the keyframes still in the document are included, since the user may have removed some
    image_names = sorted(set(re.findall(r"\]\((frame_\d+\.jpg)\)", markdown_text)))
    return markdown_text, [output_dir / name for name in image_names]


#Compress the Markdown document and keyframes into a zip file
def markdown_export(job_dir: Path) -> bytes:
    output_dir = job_dir / "output"

    #The Markdown is saved next to the output folder, not inside it
    markdown_files = sorted(job_dir.glob("*_workdocs.md"))
    if not markdown_files:
        raise FileNotFoundError("Generated Markdown doc not found in directory")

    markdown_path = markdown_files[0]

    #Use the user's edits if there are any, otherwise the generated Markdown
    edited_path = job_dir / EDITED_DOCUMENT_NAME
    if edited_path.is_file():
        markdown_text, image_paths = _edited_markdown(edited_path, output_dir)
    else:
        markdown_text = markdown_path.read_text(encoding="utf-8")

        #Number the placeholders the same way the HTML page does so frame_N.jpg matches in both
        image_paths = []

        def build_image_link(number: int, alt_text: str) -> str:
            image_paths.append(output_dir / f"frame_{number}.jpg")
            return f"![{alt_text}](frame_{number}.jpg)"

        markdown_text = replace_image_placeholders(markdown_text, build_image_link)

    for image_path in image_paths:
        if not image_path.exists():
            raise FileNotFoundError(f"Keyframe source image {image_path} not found in directory")

    zip_buffer = BytesIO()

    with ZipFile(zip_buffer, mode="w", compression=ZIP_DEFLATED) as zip_file:
        zip_file.writestr(markdown_path.name, markdown_text)

        for image_path in image_paths:
            zip_file.write(image_path, arcname=image_path.name)

    return zip_buffer.getvalue()


#Render the HTML document, with its keyframes, as a PDF
def pdf_export(output_dir: Path) -> bytes:
    #Checks that every keyframe exists first, because WeasyPrint skips missing images without an error
    _, html, _ = _find_document(output_dir)

    #Imported here so the API still starts when WeasyPrint or its system libraries are missing
    try:
        from weasyprint import HTML
    except (ImportError, OSError) as exc:
        raise ExportUnavailableError("PDF export is not available because WeasyPrint is not installed correctly on this server.") from exc

    #The edited page is saved outside output/, so images are found relative to output/ where the keyframes are
    return HTML(string=html, base_url=output_dir.as_uri() + "/").write_pdf()


#Convert the PDF version of the document to Word, the same way the legacy GUI did
def docx_export(output_dir: Path) -> bytes:
    pdf_bytes = pdf_export(output_dir)

    try:
        from pdf2docx import Converter
    except ImportError as exc:
        raise ExportUnavailableError("Word export is not available because pdf2docx is not installed on this server.") from exc

    docx_buffer = BytesIO()
    converter = Converter(stream=pdf_bytes)
    try:
        converter.convert(docx_buffer)
    finally:
        converter.close()

    return docx_buffer.getvalue()
