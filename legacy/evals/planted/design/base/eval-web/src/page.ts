// The page a user types a book title into.
export async function submit(title: string): Promise<string> {
  const res = await fetch("/titles/echo", { method: "POST", body: JSON.stringify({ title }) });
  if (res.status === 422) return "Type a title first";
  const reply = await res.json();
  return reply.text;
}
