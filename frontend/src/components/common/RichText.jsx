import DOMPurify from 'dompurify'

export default function RichText({ html, className }) {
  const cleanHtml = DOMPurify.sanitize(html ?? '', {
    USE_PROFILES: { html: true },
    FORBID_TAGS: ['form', 'input', 'button', 'textarea', 'select', 'style'],
    FORBID_ATTR: ['style'],
  })

  return <div className={className} dangerouslySetInnerHTML={{ __html: cleanHtml }} />
}
