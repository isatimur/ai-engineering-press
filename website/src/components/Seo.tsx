import { Head } from 'vite-react-ssg';
import { SITE_ORIGIN, publicUrl } from '../data/book';

export { SITE_ORIGIN };

const DEFAULT_IMAGE = '/covers/from-copilot-to-colleague.png';

type SeoProps = {
  title: string;
  description: string;
  path: string;
  image?: string;
  type?: 'book' | 'article' | 'website';
  noindex?: boolean;
  video?: { url: string; width: number; height: number; type?: string };
  lang?: string;
  alternates?: { hrefLang: string; path: string }[];
};

const absolute = (urlOrPath: string, origin: string): string =>
  urlOrPath.startsWith('http') ? urlOrPath : `${origin}${urlOrPath}`;

export const hreflangLinks = (
  alternates: SeoProps['alternates'],
): { hrefLang: string; href: string }[] => {
  if (!alternates?.length) return [];
  const links = alternates.map((a) => ({ hrefLang: a.hrefLang, href: publicUrl(a.path) }));
  const fallback = links.find((l) => l.hrefLang === 'en') ?? links[0];
  return [...links, { hrefLang: 'x-default', href: fallback.href }];
};

export const Seo = ({
  title,
  description,
  path,
  image = DEFAULT_IMAGE,
  type = 'website',
  noindex = false,
  video,
  lang,
  alternates,
}: SeoProps) => {
  const url = publicUrl(path);
  const origin = new URL(url).origin;
  const img = absolute(image, origin);
  return (
    <Head>
      <title>{title}</title>
      <meta name="description" content={description} />
      {noindex ? <meta name="robots" content="noindex, follow" /> : null}
      {lang ? <html lang={lang} /> : null}
      <link rel="canonical" href={url} />
      {hreflangLinks(alternates).map((a) => (
        <link key={a.hrefLang} rel="alternate" hrefLang={a.hrefLang} href={a.href} />
      ))}
      <meta property="og:locale" content={lang === 'ru' ? 'ru_RU' : 'en_US'} />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:url" content={url} />
      <meta property="og:image" content={img} />
      <meta property="og:type" content={type} />
      {video && <meta property="og:video" content={absolute(video.url, origin)} />}
      {video && <meta property="og:video:type" content={video.type ?? 'video/mp4'} />}
      {video && <meta property="og:video:width" content={String(video.width)} />}
      {video && <meta property="og:video:height" content={String(video.height)} />}
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:title" content={title} />
      <meta name="twitter:description" content={description} />
      <meta name="twitter:image" content={img} />
    </Head>
  );
};
