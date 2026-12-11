<script lang="ts">
  import type { Snippet } from "svelte";
  import { cx } from "./cx";

  let {
    class: className = "",
    children,
    ...rest
  }: { class?: string; children?: Snippet; [key: string]: unknown } = $props();
</script>

<label {...rest} class={cx("text-sm font-medium text-slate-700", className)}
  >{@render children?.()}</label
>
