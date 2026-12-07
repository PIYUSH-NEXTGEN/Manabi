import { GlossaryTerm } from "@/components/glossary/GlossaryTerm";
import { Tag } from "@/design/primitives";
import type { GlossaryCategory } from "@/lib/glossary";
import { techStackEntry } from "@/lib/glossary/tech";

interface TechStackTagProps {
  tag: string;
  category?: GlossaryCategory;
}

export function TechStackTag({ tag, category }: TechStackTagProps) {
  const entry = techStackEntry(tag, category);

  return (
    <Tag>
      <GlossaryTerm entry={entry} alwaysUnderline>
        {tag}
      </GlossaryTerm>
    </Tag>
  );
}
