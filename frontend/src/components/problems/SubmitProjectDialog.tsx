import { Dialog } from '@/design/primitives';
import { SubmitProjectPanel } from './SubmitProjectPanel';

export function SubmitProjectDialog({ problemId }: { problemId: number }) {
  return (
    <Dialog
      title="Submit a project"
      triggerLabel="Submit a project"
      triggerVariant="primary"
      triggerClassName="w-full"
      className="max-h-[calc(100dvh-2rem)] overflow-y-auto"
    >
      <SubmitProjectPanel problemId={problemId} embedded />
    </Dialog>
  );
}
