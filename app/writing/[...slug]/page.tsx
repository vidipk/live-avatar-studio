import { redirect } from 'next/navigation';

export default function WritingSlugRedirectPage({ params }: { params: { slug: string[] } }) {
  redirect(`/modules/ielts/writing/${params.slug.join('/')}`);
}
