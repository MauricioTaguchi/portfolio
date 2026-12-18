import { useRef, useState } from 'react';
import { Check, Copy } from 'lucide-react';
import { useTranslation } from './language';
import { emailAddress } from './links';

export default function EmailAddress() {
  const t = useTranslation();
  const address = useRef<HTMLSpanElement>(null);
  const [result, setResult] = useState<'copied' | 'manual' | null>(null);
  const label = t('Copy email address', 'Copiar endereço de e-mail');

  async function copyAddress() {
    setResult(null);
    try {
      await navigator.clipboard.writeText(emailAddress);
      setResult('copied');
    } catch {
      const text = address.current;
      if (!text) return;
      text.focus({ preventScroll: true });
      window.getSelection()?.selectAllChildren(text);
      setResult('manual');
    }
  }

  return (
    <div className="email-address">
      <span className="contact-email" ref={address} tabIndex={-1} dir="ltr">{emailAddress}</span>
      <button type="button" className="copy-address" title={label} aria-label={label} onClick={copyAddress}>
        {result === 'copied' ? <Check size={17} /> : <Copy size={17} />}
        <span>{t('Copy', 'Copiar')}</span>
      </button>
      <span className="copy-status" role="status">
        {result === 'copied' && t('Email address copied.', 'Endereço de e-mail copiado.')}
        {result === 'manual' && t(
          'Automatic copy failed. Copy the address above manually.',
          'A cópia automática falhou. Copie o endereço acima manualmente.',
        )}
      </span>
    </div>
  );
}
