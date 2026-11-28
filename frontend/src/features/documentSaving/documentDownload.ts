export type DocumentFormat = 'html' | 'markdown' | 'pdf' | 'docx'

export const DOCUMENT_FORMATS: { id: DocumentFormat, label: string, contents: string, extension: string }[] = [
    {
        id: 'html',
        label: 'HTML',
        contents: 'A .zip file with the HTML document and your selected keyframe images.',
        extension: 'zip',
    },
    {
        id: 'markdown',
        label: 'Markdown',
        contents: 'A .zip file with the Markdown document and your selected keyframe images.',
        extension: 'zip',
    },
    {
        id: 'pdf',
        label: 'PDF',
        contents: 'A single PDF with your selected keyframe images included.',
        extension: 'pdf',
    },
    {
        id: 'docx',
        label: 'Word',
        contents: 'A single Word document with your selected keyframe images included. It is converted from the PDF, so the layout may differ slightly.',
        extension: 'docx',
    },
]

function describeError(detail: unknown, status: number): string {
    if (typeof detail === 'string' && detail) return detail

    if (detail && typeof detail === 'object' && 'message' in detail && typeof detail.message === 'string') {
        return detail.message
    }

    return `Failed to save the document: HTTP ${status}`
}

function filenameFromHeader(header: string | null): string | null {
    const match = header?.match(/filename="?([^";]+)"?/i)
    return match ? match[1] : null
}

function saveBlob(blob: Blob, filename: string) {
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    link.remove()

    setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export async function downloadDocument(uploadId: string, format: DocumentFormat = 'html'): Promise<string> {
    const response = await fetch(`/api/documents/${uploadId}/download?format=${format}`)

    if (!response.ok) {
        const body = await response.json().catch(() => null)
        throw new Error(describeError(body?.detail, response.status))
    }

    const extension = DOCUMENT_FORMATS.find(option => option.id === format)?.extension ?? 'zip'
    const filename = filenameFromHeader(response.headers.get('Content-Disposition')) ?? `documentation-${uploadId}.${extension}`
    saveBlob(await response.blob(), filename)

    return filename
}
