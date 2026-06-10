export type Source = {
  id: string;
  name: string;
  entity_type: string;
  score: number;
  text: string;
};

export type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  isStreaming?: boolean;
};
