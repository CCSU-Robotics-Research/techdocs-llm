import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import Button from '../../components/ui/Button/Button.tsx'
import {
    DOCUMENT_FORMATS,
    downloadDocument,
    type DocumentFormat
} from '../../features/documentSaving/documentDownload.ts'
import { useAppState } from '../../hooks/globalHook.ts'

// Final page of the workflow: the user saves the finished documentation and keyframes to their computer in the format they choose.
export default function ResultPage() {
    const navigate = useNavigate()
    const { result } = useAppState()

    const [format, setFormat] = useState<DocumentFormat>('html')
    const [saving, setSaving] = useState(false)
    const [savedFile, setSavedFile] = useState('')
    const [error, setError] = useState('')

    if (!result) return <Navigate to="/upload" replace />
    if (result.status !== 'keyframes_finalized') return <Navigate to="/image-selection" replace />

    const uploadId = result.upload_id
    const selected = DOCUMENT_FORMATS.find(option => option.id === format) ?? DOCUMENT_FORMATS[0]

    function chooseFormat(next: DocumentFormat) {
        setFormat(next)
        setSavedFile('')
        setError('')
    }

    async function handleSave() {
        setSaving(true)
        setSavedFile('')
        setError('')

        try {
            setSavedFile(await downloadDocument(uploadId, format))
        } catch (error) {
            setError(error instanceof Error ? error.message : 'Failed to save the document')
        } finally {
            setSaving(false)
        }
    }

    return (
        <section className="result">
            <h2>Video Processing Successful!</h2>
            <p className="result__meta">
                Your documentation and the keyframe images you selected are ready to save.
            </p>

            <fieldset className="result__formats" disabled={saving}>
                <legend>File format</legend>
                <div className="result__format-list">
                    {DOCUMENT_FORMATS.map(option => (
                        <label key={option.id} className="result__format">
                            <input
                                type="radio"
                                name="format"
                                value={option.id}
                                checked={format === option.id}
                                onChange={() => chooseFormat(option.id)}
                            />
                            {option.label}
                        </label>
                    ))}
                </div>
            </fieldset>
            <p className="result__meta">{selected.contents}</p>

            <div className="result__actions">
                <Button onClick={handleSave} disabled={saving}>
                    {saving ? 'Preparing download…' : 'Download Documentation'}
                </Button>
            </div>

            {savedFile && (
                <p className="result__status" role="status">
                    Saved {savedFile}. Check your browser&apos;s downloads folder.
                </p>
            )}
            {error && (
                <p className="result__error" role="alert">
                    {error}
                </p>
            )}

            <div className="result__actions">
                <Button variant="secondary" onClick={() => navigate('/preview')}>Back to Preview</Button>
                <Button variant="secondary" onClick={() => navigate('/upload')}>Back to Main Page</Button>
            </div>
        </section>
    )
}
