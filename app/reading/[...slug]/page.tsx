import { redirect } from 'next/navigation';

export default function ReadingSlugRedirectPage({ params }: { params: { slug: string[] } }) {
  redirect(`/modules/ielts/reading/${params.slug.join('/')}`);
}
