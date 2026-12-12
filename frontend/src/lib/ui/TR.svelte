<script lang="ts">
  import type { Snippet } from "svelte";
  import { cx } from "./cx";

  let {
    class: className = "",
    children,
    ...rest
  }: { class?: string; children?: Snippet; [key: string]: unknown } = $props();
</script>

<tr {...rest} class={cx("transition-colors hover:bg-slate-50", className)}
  >{@render children?.()}</tr
>
