import re
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from backend.generatePage import replace_image_placeholders




#Raised when the converter for a format is not installed on this machine
class ExportUnavailableError(RuntimeError):
    pass


#Find the generated HTML and the keyframe images it uses
def _find_document(output_dir: Path) -> tuple[Path, list[Path]]:
    html_file = sorted(output_dir.glob("*.html"))

    #Error handling
    if not html_file:
        raise FileNotFoundError("Generated HTML doc not found in directory")


    html_path = html_file[0]
    html = html_path.read_text(encoding="utf-8")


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

    return html_path, image_paths


#Compress HTML export and keyframes into a zip file
def html_export(output_dir: Path) -> bytes:
    html_path, image_paths = _find_document(output_dir)

    #Build zip file in memory to avoid duplicate temp files override popup
    zip_buffer = BytesIO()

    with ZipFile(zip_buffer, mode="w", compression=ZIP_DEFLATED) as zip_file:
        #Add HTML file to zip
        zip_file.write(html_path, arcname=html_path.name)

        #Add keyframe files to zip
        for image_path in image_paths:
            zip_file.write(image_path, arcname=image_path.name)

    #Return the compressed zip file as bytes
    return zip_buffer.getvalue()


#Compress the Markdown document and keyframes into a zip file
def markdown_export(job_dir: Path) -> bytes:
    output_dir = job_dir / "output"

    #The Markdown is saved next to the output folder, not inside it
    markdown_files = sorted(job_dir.glob("*_workdocs.md"))
    if not markdown_files:
        raise FileNotFoundError("Generated Markdown doc not found in directory")

    markdown_path = markdown_files[0]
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
    html_path, _ = _find_document(output_dir)

    #Imported here so the API still starts when WeasyPrint or its system libraries are missing
    try:
        from weasyprint import HTML
    except (ImportError, OSError) as exc:
        raise ExportUnavailableError("PDF export is not available because WeasyPrint is not installed correctly on this server.") from exc

    return HTML(filename=str(html_path)).write_pdf()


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
