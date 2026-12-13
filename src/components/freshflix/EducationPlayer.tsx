import { Component, lazy, Suspense, useEffect, useState, type ReactNode } from 'react';
import { ExternalLink, Play, RotateCcw } from 'lucide-react';
import { Button } from './ui/button';
import { VideoLoader } from './VideoLoader';
import { useDockItem } from '@/lib/freshflix/video-dock';
import type { EducationVideo } from '@/lib/freshflix/educational-videos';
const MoviePlayer = lazy(() => import('./MoviePlayer'));
class PlaybackBoundary extends Component<{ children: ReactNode; onError: () => void }, { failed: boolean }> {
  override state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  override componentDidCatch() { this.props.onError(); }
  override render() { return this.state.failed ? null : this.props.children; }
}
export function EducationPlayer({ video }: { video: EducationVideo }) {
  const src = `https://www.youtube.com/watch?v=${video.id}`;
  const dock = useDockItem();
  const [playing, setPlaying] = useState(false);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    if (dock?.kind === 'movie' && dock.src === src && dock.path === window.location.pathname) setPlaying(true);
  }, [dock?.session, src]);
  const play = () => { setFailed(false); setAttempt(n => n + 1); setPlaying(true); };
  return <div className="relative aspect-video w-full overflow-hidden bg-muted sm:rounded-lg">
    {playing && !failed ? <PlaybackBoundary key={attempt} onError={() => setFailed(true)}><Suspense fallback={<VideoLoader />}>
      <MoviePlayer src={src} title={video.title} youtube onError={() => setFailed(true)} />
    </Suspense></PlaybackBoundary> : <>
      <img src={`https://i.ytimg.com/vi/${video.id}/hqdefault.jpg`} alt={video.title} className="absolute inset-0 h-full w-full object-contain" />
      <div className="absolute inset-0 flex flex-col items-center justify-end gap-3 bg-gradient-to-t from-background/90 via-background/25 to-transparent p-4 text-center">
        {failed && <p className="text-sm text-foreground">This lesson could not play here.</p>}
        <div className="flex flex-wrap justify-center gap-3">
          <Button className="min-h-11" onClick={play}>{failed ? <RotateCcw /> : <Play className="fill-current" />}{failed ? 'Try again' : 'Play Video'}</Button>
          {failed && <Button asChild variant="secondary"><a href={src} target="_blank" rel="noopener noreferrer"><ExternalLink />Watch on YouTube</a></Button>}
        </div>
      </div>
    </>}
  </div>;
}
