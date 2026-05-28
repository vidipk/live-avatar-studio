import { redirect } from 'next/navigation';

export default function SpeakingSlugRedirectPage({ params }: { params: { slug: string[] } }) {
  redirect(`/modules/ielts/speaking/${params.slug.join('/')}`);
}
