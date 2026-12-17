import { useTranslation } from './language';
import { assetUrl } from './lib/assets';

export default function HeroPortrait() {
  const t = useTranslation();

  return (
    <div className="portrait-stage">
      <img
        src={assetUrl('images/portrait.webp')}
        alt={t('Portrait of Maurício Taguchi', 'Retrato de Maurício Taguchi')}
        width={1086}
        height={1448}
        fetchPriority="high"
      />
    </div>
  );
}
