import { Head } from 'vite-react-ssg';

export const JsonLd = ({ data }: { data: object | object[] }) => {
  const json = JSON.stringify(data).replace(/</g, '\\u003c');
  return (
    <Head>
      <script type="application/ld+json">{json}</script>
    </Head>
  );
};
