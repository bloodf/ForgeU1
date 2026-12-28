import type { Messages } from "@/lib/messages";
import { Children, cloneElement, isValidElement, type ReactNode } from "react";
import { CircleAlert, FlaskConical, Info, Lightbulb, OctagonAlert, TriangleAlert } from "lucide-react";

const labels = {
  note: ["Note", Info],
  tip: ["Tip", Lightbulb],
  important: ["Important", CircleAlert],
  warning: ["Warning", TriangleAlert],
  caution: ["Caution", OctagonAlert],
  experimental: ["Experimental", FlaskConical],
} as const;

export function Callout({ children, messages }: { children?: ReactNode; messages: Messages }) {
  const blocks = Children.toArray(children);
  const index = blocks.findIndex((block) => typeof block !== "string" || block.trim());
  const first = blocks[index];
  if (isValidElement<{ children?: ReactNode }>(first) && first.type === "p") {
    const content = Children.toArray(first.props.children);
    const prefix = content[0];
    let kind: string | undefined;
    if (typeof prefix === "string") {
      const match = prefix.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*/i);
      if (match) {
        kind = match[1];
        content[0] = prefix.slice(match[0].length);
      }
    } else if (
      isValidElement<{ children?: ReactNode }>(prefix) &&
      prefix.type === "strong" &&
      typeof prefix.props.children === "string"
    ) {
      // Markdown authors put the colon either inside or just after the bold label.
      const match = prefix.props.children.match(/^(Note|Tip|Important|Warning|Caution|Experimental)(:?)$/i);
      const rest = content[1];
      if (match && (match[2] || (typeof rest === "string" && rest.startsWith(":")))) {
        kind = match[1];
        content.shift();
        if (typeof rest === "string") content[0] = rest.replace(/^:?\s*/, "");
      }
    }
    if (kind) {
      const name = kind.toLowerCase() as keyof typeof labels;
      const [, Icon] = labels[name];
      const label = messages[name];
      blocks.splice(index, 1, ...(content.some(Boolean) ? [cloneElement(first, {}, content)] : []));
      return (
        <blockquote className={`callout ${name}`}>
          <div className="callout-label">
            <Icon size={18} />
            {label}
          </div>
          {blocks}
        </blockquote>
      );
    }
  }
  return <blockquote>{children}</blockquote>;
}
