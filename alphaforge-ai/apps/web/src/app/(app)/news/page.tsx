import type { Metadata } from 'next';
import { LiveNewsFeed } from '../../../components/news/LiveNewsFeed';

export const metadata: Metadata = {
    title: 'News Intelligence'
};

export default function NewsPage() {
    return (
        <div className="h-full flex flex-col bg-[#09090b]">
            <LiveNewsFeed />
        </div>
    );
}
