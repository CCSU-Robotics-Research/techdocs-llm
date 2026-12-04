import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import PreviewPage from './PreviewPage.tsx'
import { useAppState } from '../../hooks/globalHook.ts'
import type { ProcessResult } from '../../features/contextModification/components/types.ts'

vi.mock('../../hooks/globalHook.ts', () => ({
    useAppState: vi.fn(),
}))

function renderPreviewPage(result: ProcessResult | null, theme: 'light' | 'dark' = 'light') {
    vi.mocked(useAppState).mockReturnValue({
        theme,
        setTheme: () => undefined,
        video: null,
        context: '',
        result,
        setVideo: () => undefined,
        setContext: () => undefined,
        setResult: () => undefined,
    })
    return render(
        <MemoryRouter initialEntries={['/preview']}>
            <Routes>
                <Route path="/preview" element={<PreviewPage />} />
                <Route path="/upload" element={<p>Upload page</p>} />
                <Route path="/image-selection" element={<p>Image selection page</p>} />
                <Route path="/document-editor" element={<p>Document editor page</p>} />
                <Route path="/result" element={<p>Export page</p>} />
            </Routes>
        </MemoryRouter>,
    )
}

describe('PreviewPage', () => {
    afterEach(() => {
        cleanup()
    })

    it('redirects to upload when there is no result', () => {
        renderPreviewPage(null)

        expect(screen.getByText('Upload page')).toBeTruthy()
    })

    it('redirects to image selection when the document is still a draft', () => {
        renderPreviewPage({ upload_id: 'abc123', status: 'done', html_file: 'input_workdocs.html' })

        expect(screen.getByText('Image selection page')).toBeTruthy()
        expect(screen.queryByRole('progressbar')).toBeNull()
    })

    it('requests a dark preview when dark mode is selected', () => {
        renderPreviewPage({ upload_id: 'abc123', status: 'keyframes_finalized', html_file: 'input_workdocs.html' }, 'dark')

        const frame = screen.getByTitle('Generated documentation')
        expect(frame.getAttribute('src')).toBe('/api/documents/abc123?theme=dark')
        expect(frame.getAttribute('sandbox')).toBe('')
    })

    it('shows the finished document at 100% and opens the editor', () => {
        renderPreviewPage({ upload_id: 'abc123', status: 'keyframes_finalized', html_file: 'input_workdocs.html' })

        const frame = screen.getByTitle('Generated documentation')
        expect(screen.getByRole('progressbar').getAttribute('value')).toBe('100')
        expect(frame.getAttribute('src')).toBe('/api/documents/abc123?theme=light')
        expect(frame.getAttribute('sandbox')).toBe('')

        fireEvent.click(screen.getByRole('button', { name: 'Edit Document' }))

        expect(screen.getByText('Document editor page')).toBeTruthy()
    })

    it('opens the export page to save the document', () => {
        renderPreviewPage({ upload_id: 'abc123', status: 'keyframes_finalized', html_file: 'input_workdocs.html' })

        fireEvent.click(screen.getByRole('button', { name: 'Save Document' }))

        expect(screen.getByText('Export page')).toBeTruthy()
    })
})
