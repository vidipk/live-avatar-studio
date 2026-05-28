import { redirect } from 'next/navigation';

export default function ListeningSlugRedirectPage({ params }: { params: { slug: string[] } }) {
  redirect(`/modules/ielts/listening/${params.slug.join('/')}`);
}
