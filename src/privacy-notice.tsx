import { useTranslation } from './language';
import { email, emailAddress } from './links';

export default function PrivacyNotice() {
  const t = useTranslation();
  return (
    <section id="privacidade" tabIndex={-1} aria-labelledby="privacy-title">
      <h3 id="privacy-title">{t('Privacy notice', 'Aviso de privacidade')}</h3>
      <div>
        <p>
          {t(
            'The form uses your name, email, topic and message to prepare a draft in this tab. The site does not save or send it. You can copy it to your clipboard or open it in your email app.',
            'O formulário usa nome, e-mail, assunto e mensagem para preparar o rascunho nesta aba. O site não salva nem envia o texto. Você pode copiá-lo para a área de transferência ou abri-lo no aplicativo de e-mail.',
          )}
        </p>
        <p>
          {t(
            'GitHub Pages hosts this site and logs IP addresses for security. Your browser can remember the language and theme in local storage. Clear site data in your browser to remove these preferences.',
            'O GitHub Pages hospeda o site e registra endereços IP por segurança. O navegador pode guardar idioma e tema no armazenamento local. Para remover essas preferências, limpe os dados do site no navegador.',
          )}
        </p>
        <p>
          {t(
            'I’m Maurício Taguchi. I use messages you send via email (Gmail) or LinkedIn to respond to your request. To request access, correction or deletion of your data, email me at',
            'Sou Maurício Taguchi. Uso as mensagens que você envia por e-mail (Gmail) ou LinkedIn para responder ao seu pedido. Para solicitar acesso, correção ou exclusão dos seus dados, escreva para',
          )}{' '}
          <a href={email} dir="ltr">{emailAddress}</a>
        </p>
      </div>
    </section>
  );
}
