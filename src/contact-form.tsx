import { useEffect, useRef, useState, type FormEvent } from 'react';
import { ArrowUpRight, Check, Copy } from 'lucide-react';
import { useLanguage, useTranslation } from './language';
import { email, linkedin } from './links';

export default function ContactForm() {
  const t = useTranslation();
  const { language } = useLanguage();
  const messageRef = useRef<HTMLTextAreaElement>(null);
  const draftRef = useRef<HTMLTextAreaElement>(null);
  const messageTooShort = t(
    'Please enter at least 10 characters, excluding spaces at either end.',
    'Escreva pelo menos 10 caracteres, sem contar os espaços no início e no fim.',
  );
  const [topic, setTopic] = useState('data');
  const [prepared, setPrepared] = useState<{
    name: string;
    email: string;
    message: string;
    topic: string;
  } | null>(null);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');
  const contactTopics = [
    { label: t('Data and BI', 'Dados e BI'), value: 'data', phrase: t('data and BI', 'dados e BI') },
    { label: t('Automation', 'Automação'), value: 'automation', phrase: t('automation', 'automação') },
    {
      label: t('Data pipeline', 'Pipeline de dados'),
      value: 'pipeline',
      phrase: t('a data pipeline', 'um pipeline de dados'),
    },
    {
      label: t('Web application', 'Aplicação web'),
      value: 'web',
      phrase: t('a web application', 'uma aplicação web'),
    },
    {
      label: t('Career opportunity', 'Oportunidade profissional'),
      value: 'career',
      phrase: t('a career opportunity', 'uma oportunidade profissional'),
    },
    {
      label: t('Something else', 'Outro assunto'),
      value: 'other',
      phrase: t('something else', 'outro assunto'),
    },
  ];
  const selected = prepared ? contactTopics.find((item) => item.value === prepared.topic) : null;
  function prepareMessage() {
    if (!prepared || !selected) return '';
    const { name, message, email: replyAddress } = prepared;
    if (language === 'ja') {
      return `Maurício Taguchi 様\n\n${name}と申します。${selected.phrase}についてご連絡いたしました。\n\n${message}\n\n返信先：${replyAddress}`;
    }
    if (language === 'pt') {
      return `Olá, Maurício! Meu nome é ${name}.\n\nGostaria de conversar sobre ${selected.phrase}.\n\n${message}\n\nMeu e-mail: ${replyAddress}`;
    }
    return `Hello, Maurício! My name is ${name}.\n\nI’d like to discuss ${selected.phrase}.\n\n${message}\n\nMy email: ${replyAddress}`;
  }
  const message = prepareMessage();
  function invalidateDraft() {
    setPrepared(null);
    setCopied(false);
    setError('');
  }
  function prepare(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    const body = messageRef.current;
    if (body && body.value.trim().length < 10) {
      body.setCustomValidity(messageTooShort);
      body.reportValidity();
      return;
    }
    setPrepared({
      name: String(data.get('name')).trim(),
      email: String(data.get('email')).trim(),
      message: String(data.get('message')).trim(),
      topic,
    });
    setCopied(false);
    setError('');
  }
  async function copy() {
    try {
      await navigator.clipboard.writeText(message);
      setCopied(true);
      setError('');
    } catch {
      draftRef.current?.focus();
      draftRef.current?.select();
      setCopied(false);
      setError(
        t(
          'Copy the draft manually or open it in your email app.',
          'Copie o rascunho manualmente ou abra a mensagem no seu aplicativo de e-mail.',
        ),
      );
    }
  }
  useEffect(() => {
    const body = messageRef.current;
    if (body?.validity.customError) body.setCustomValidity(messageTooShort);
    setCopied(false);
    setError('');
  }, [language, messageTooShort]);
  const emailDraft =
    email + '?subject=' + encodeURIComponent(selected?.label ?? '') + '&body=' + encodeURIComponent(message);
  return (
    <div className="contact-form-wrap">
      <h3>{t('Write a message', 'Escreva sua mensagem')}</h3>
      <p className="form-note">
        {t(
          'Prepare your message, then open it in your email app or copy it to LinkedIn.',
          'Você pode abrir o rascunho no seu e-mail ou copiar o texto para o LinkedIn.',
        )}
      </p>
      <form onSubmit={prepare} onInput={invalidateDraft} spellCheck={false}>
        <div className="form-pair">
          <label>
            {t('Your name', 'Seu nome')}
            <input
              name="name"
              autoComplete="name"
              required
              pattern=".*\S.*"
              maxLength={100}
              placeholder={t('What should I call you?', 'Como posso chamar você?')}
            />
          </label>
          <label>
            {t('E-mail', 'E-mail')}
            <input
              name="email"
              type="email"
              autoComplete="email"
              required
              maxLength={150}
              placeholder={t('you@company.com', 'voce@empresa.com')}
            />
          </label>
        </div>
        <label>
          {t('What would you like to discuss?', 'Sobre o que gostaria de conversar?')}
          <select
            className="contact-select"
            aria-label={t('Project type', 'Tipo de projeto')}
            value={topic}
            onChange={(event) => {
              setTopic(event.target.value);
              invalidateDraft();
            }}
          >
            {contactTopics.map(({ label, value }) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label>
          {t('Your message', 'Sua mensagem')}
          <textarea
            ref={messageRef}
            name="message"
            onInput={(e) => e.currentTarget.setCustomValidity('')}
            required
            minLength={10}
            maxLength={2500}
            rows={3}
            placeholder={t(
              'For example, I need to match two reports before Friday.',
              'Preciso conferir dois relatórios até sexta-feira.',
            )}
          />
        </label>
        <button type="submit" className="contact-submit">
          {t('Prepare message', 'Preparar mensagem')} <ArrowUpRight size={20} />
        </button>
        <p className="privacy-note">
          {t(
            'The draft stays in this browser until you copy it or open your email app. Leave out confidential data.',
            'O rascunho fica neste navegador até você copiar ou abrir o e-mail. Evite incluir dados confidenciais.',
          )}{' '}
          <a href="#privacidade">{t('Privacy notice', 'Aviso de privacidade')}</a>
        </p>
      </form>
      {prepared ? (
        <div className="prepared-message" role="status">
          <h4>{t('Your message is ready to copy', 'Sua mensagem está pronta')}</h4>
          <textarea
            ref={draftRef}
            aria-label={t('Prepared message', 'Mensagem preparada')}
            value={message}
            readOnly
            rows={6}
          />
          <div>
            <a className="open-email" href={emailDraft}>
              {t('Open email draft', 'Abrir rascunho de e-mail')} <ArrowUpRight size={16} />
            </a>
            <button onClick={copy}>
              {copied ? <Check size={16} /> : <Copy size={16} />}{' '}
              {copied ? t('Copied', 'Copiada') : t('Copy message', 'Copiar mensagem')}
            </button>
            <a href={linkedin} target="_blank" rel="noreferrer">
              {t('Open LinkedIn', 'Abrir LinkedIn')} <ArrowUpRight size={16} />
            </a>
          </div>
          {error ? <p role="alert">{error}</p> : null}
        </div>
      ) : null}
    </div>
  );
}
