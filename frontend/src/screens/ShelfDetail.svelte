<script>
  import {
    Button,
    Card,
    CardContent,
    CardDescription,
    CardHeader,
    CardTitle,
    Empty,
    Icon,
    Input,
    Label,
    Tabs,
  } from "@/lib/ui";
  import { brand } from "@/lib/brand";
  import { useNavigate } from "@/lib/navigate";
  import { api } from "@/api/client";

  const navigate = useNavigate();

  const ink = brand.primaryColor;
  const paper = brand.backgroundColor;
  const muted = brand.neutralColor;
  const line = "rgba(23, 23, 23, 0.12)";
  const tint = "rgba(23, 23, 23, 0.04)";
  const focus = "focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2";
  const num = "font-variant-numeric: tabular-nums";

  const MAX_BOOKS_PER_SHELF = 50;
  // Which shelf this screen shows. Routing does not yet carry the shelf id the
  // person clicked through on My Shelves, so this is the one shelf it can reach
  // until that is wired; GET /shelves/{shelf_id}/books is still a real call, and
  // a shelf that call cannot find (AC-011) is handled below regardless of id.
  const shelf = { id: "shf_7c21", name: "Translated fiction", created_at: "4 Nov 2026" };
  const slots = Array.from({ length: MAX_BOOKS_PER_SHELF }, (_, i) => i);
  const filters = [
    { key: "all", label: "All" },
    { key: "read", label: "Read" },
    { key: "unread", label: "Not read" },
  ];

  // Loaded from GET /shelves/{shelf_id}/books, newest first (AC-011). A shelf that
  // belongs to someone else comes back as "not found" rather than any of its books.
  let books = $state([]);
  let notFound = $state(false);
  let loadError = $state("");

  let filter = $state("all");
  let title = $state("");
  let author = $state("");
  let titleError = $state("");
  let authorError = $state("");
  let formNotice = $state("");
  let flash = $state("");
  let editingId = $state(null);
  let editTitle = $state("");
  let editAuthor = $state("");
  let editError = $state("");
  let saving = $state(false);
  let confirmId = $state(null);
  let loading = $state(true);
  let adding = $state(false);
  let togglingId = $state(null);
  let toggleError = $state("");
  let deletingId = $state(null);
  let deleteError = $state("");

  async function load() {
    loading = true;
    loadError = "";
    try {
      const { data, error } = await api.GET("/shelves/{shelf_id}/books", {
        params: { path: { shelf_id: shelf.id } },
      });
      if (error) {
        if (error.error === "shelf_not_found") {
          notFound = true;
        } else {
          loadError = "The shelf's books could not be loaded. Try again.";
        }
        return;
      }
      notFound = false;
      // AC-024: GET /shelves/{shelf_id}/books already returns the shelf's books newest
      // first, each with title, author and read status; no re-sorting is needed here.
      books = data.books.map((b) => ({
        id: b.id,
        title: b.title,
        author: b.author,
        is_read: b.is_read,
      }));
    } catch {
      loadError = "The shelf's books could not be loaded. Try again.";
    } finally {
      loading = false;
    }
  }

  $effect(() => {
    load();
  });

  const total = $derived(books.length);
  const isFull = $derived(total >= MAX_BOOKS_PER_SHELF);
  const spaces = $derived(MAX_BOOKS_PER_SHELF - total);
  const visible = $derived(
    filter === "all" ? books : books.filter((b) => (filter === "read" ? b.is_read : !b.is_read)),
  );
  const countLine = $derived(
    filter === "all"
      ? `${books.length} ${books.length === 1 ? "book" : "books"}, newest first.`
      : filter === "read"
        ? `${visible.length} marked read of ${books.length}.`
        : `${visible.length} still to read of ${books.length}.`,
  );

  async function addBook(e) {
    e.preventDefault();
    const t = title.trim();
    const a = author.trim();
    // AC-023: title and author are both required; a missing one is caught before any call.
    titleError = t ? "" : "Title and author are required.";
    authorError = a ? "" : "Title and author are required.";
    formNotice = "";
    if (!t || !a) return;
    adding = true;
    try {
      const { data, error } = await api.POST("/shelves/{shelf_id}/books", {
        params: { path: { shelf_id: shelf.id } },
        body: { title: t, author: a },
      });
      if (error) {
        if (error.error === "title_and_author_required") {
          titleError = "Title and author are required.";
          authorError = "Title and author are required.";
        } else if (error.error === "shelf_full") {
          // AC-031: the server is the source of truth for the configured limit
          // (AC-032); its "shelf full" answer is what keeps the book off the shelf.
          formNotice = `This shelf is full. Delete a book to make room for "${t}".`;
        } else {
          formNotice = error.message || "The book could not be added. Try again.";
        }
        return;
      }
      // AC-022: the book is added to the shelf with a read status of not-read.
      books = [
        {
          id: data.id,
          title: data.title,
          author: data.author,
          is_read: data.is_read,
        },
        ...books,
      ];
      flash = `Added "${t}" to ${shelf.name}.`;
      title = "";
      author = "";
      filter = "all";
    } catch {
      formNotice = "The book could not be added. Try again.";
    } finally {
      adding = false;
    }
  }

  async function toggleRead(id) {
    const current = books.find((x) => x.id === id);
    if (!current || togglingId) return;
    const nextRead = !current.is_read;
    togglingId = id;
    toggleError = "";
    try {
      const { data, error } = await api.PATCH("/books/{book_id}", {
        params: { path: { book_id: id } },
        body: { title: current.title, author: current.author, is_read: nextRead },
      });
      if (error) {
        toggleError = `"${current.title}" could not be updated. Try again.`;
        return;
      }
      // AC-026 / AC-027: the book's read status flips to what the PATCH call returns.
      books = books.map((b) => (b.id === id ? { ...b, is_read: data.is_read } : b));
      flash = `"${current.title}" is now marked ${data.is_read ? "read" : "not read"}.`;
    } catch {
      toggleError = `"${current.title}" could not be updated. Try again.`;
    } finally {
      togglingId = null;
    }
  }

  function startEdit(b) {
    confirmId = null;
    editingId = b.id;
    editTitle = b.title;
    editAuthor = b.author;
    editError = "";
  }

  async function saveEdit(e) {
    e.preventDefault();
    const t = editTitle.trim();
    const a = editAuthor.trim();
    // AC-029: clearing either field is caught before any call, and nothing is saved.
    if (!t || !a) {
      editError = "Title and author are required.";
      return;
    }
    const current = books.find((b) => b.id === editingId);
    if (!current || saving) return;
    saving = true;
    editError = "";
    try {
      const { data, error } = await api.PATCH("/books/{book_id}", {
        params: { path: { book_id: editingId } },
        body: { title: t, author: a, is_read: current.is_read },
      });
      if (error) {
        if (error.error === "title_and_author_required") {
          editError = "Title and author are required.";
        } else {
          editError = "The book could not be saved. Try again.";
        }
        return;
      }
      // AC-028: the book keeps its place on the shelf; only its title and author change.
      books = books.map((b) =>
        b.id === editingId ? { ...b, title: data.title, author: data.author } : b,
      );
      flash = `Saved changes to "${data.title}".`;
      editingId = null;
      editError = "";
    } catch {
      editError = "The book could not be saved. Try again.";
    } finally {
      saving = false;
    }
  }

  async function removeBook(id) {
    const b = books.find((x) => x.id === id);
    if (!b || deletingId) return;
    deletingId = id;
    deleteError = "";
    try {
      const { error } = await api.DELETE("/books/{book_id}", {
        params: { path: { book_id: id } },
      });
      if (error) {
        deleteError = `"${b.title}" could not be deleted. Try again.`;
        return;
      }
      // AC-030: the book is removed from the shelf and no longer appears in the list.
      books = books.filter((x) => x.id !== id);
      confirmId = null;
      flash = `Deleted "${b.title}". One space is free on this shelf.`;
    } catch {
      deleteError = `"${b.title}" could not be deleted. Try again.`;
    } finally {
      deletingId = null;
    }
  }

  function refresh() {
    if (loading) return;
    flash = "";
    load();
  }

  function focusTitle() {
    const el = document.getElementById("book-title");
    if (el) el.focus();
  }

  function onKeydown(e) {
    if (e.key === "Escape") {
      editingId = null;
      confirmId = null;
    }
  }
</script>

<svelte:window onkeydown={onKeydown} />

<div
  class="mx-auto w-full max-w-[1024px] px-6 py-10"
  style="font-family: {brand.fontBody}; color: {ink}; background: {paper}"
>
  <nav aria-label="Breadcrumb">
    <ol class="flex items-center gap-2 text-[13px]">
      <li>
        <button
          type="button"
          onclick={() => navigate("shelves")}
          class="rounded-[4px] py-1 underline underline-offset-4 transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
          style="outline-color: {ink}">My shelves</button
        >
      </li>
      <li aria-hidden="true" style="color: {muted}">
        <Icon name="ChevronRight" class="h-3 w-3" />
      </li>
      <li aria-current="page" style="color: {muted}">{shelf.name}</li>
    </ol>
  </nav>

  {#if notFound}
    <div class="mt-10 rounded-[6px] border px-6 py-10" style="border-color: {line}">
      <Empty
        title="Shelf not found"
        description="This shelf does not exist, or it belongs to someone else. You can only see and manage your own shelves."
      >
        {#snippet action()}
          <Button
            type="button"
            onclick={() => navigate("shelves")}
            class="min-h-[44px] rounded-full px-6 text-[14px] transition-opacity duration-200 hover:opacity-80 motion-reduce:transition-none {focus}"
            style="background: {ink}; color: {paper}; outline-color: {ink}"
            >Back to my shelves</Button
          >
        {/snippet}
      </Empty>
    </div>
  {:else}
    <header class="mt-6 flex flex-wrap items-end justify-between gap-6">
      <div>
        <h1 class="text-[24px] leading-tight" style="font-family: {brand.fontHeading}">
          {shelf.name}
        </h1>
        <p class="mt-1 text-[14px]" style="color: {muted}; {num}">
          Shelf started {shelf.created_at}. Every shelf holds up to {MAX_BOOKS_PER_SHELF} books.
        </p>
      </div>
      <div class="flex flex-col items-start gap-2 sm:items-end">
        <div class="flex gap-[2px]" aria-hidden="true">
          {#each slots as i (i)}
            <span
              class="h-5 w-[3px] rounded-[1px] transition-colors duration-200 motion-reduce:transition-none"
              style="background: {i < total ? ink : 'rgba(23, 23, 23, 0.15)'}"
            ></span>
          {/each}
        </div>
        <p class="text-[13px]" style="color: {muted}; {num}">
          {total} of {MAX_BOOKS_PER_SHELF} spaces used{isFull
            ? ". Shelf is full"
            : `. ${spaces} free`}.
        </p>
      </div>
    </header>

    <Card
      class="mt-8 rounded-[6px] border shadow-none"
      style="border-color: {line}; background: {paper}"
    >
      <CardHeader>
        <CardTitle class="text-[18px]" style="font-family: {brand.fontHeading}"
          >Add a book</CardTitle
        >
        <CardDescription class="text-[14px]" style="color: {muted}">
          Title and author are both required. New books land at the top, marked not read.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {#if isFull}
          <p
            class="mb-4 flex items-start gap-2 rounded-[6px] border px-4 py-3 text-[14px]"
            style="border-color: {line}; background: {tint}"
          >
            <Icon name="AlertCircle" class="mt-[2px] h-4 w-4 shrink-0" aria-hidden="true" />
            <span>
              <strong class="font-medium">This shelf is full.</strong> It holds {MAX_BOOKS_PER_SHELF}
              books, the most allowed. Delete one below to free a space.
            </span>
          </p>
        {/if}

        <form
          onsubmit={addBook}
          novalidate
          class="grid gap-4 sm:grid-cols-2 lg:grid-cols-[1fr_1fr_auto]"
        >
          <div class="min-w-0">
            <Label for="book-title" class="block text-[13px] font-medium">Title</Label>
            <Input
              id="book-title"
              bind:value={title}
              placeholder="The Vegetarian"
              aria-describedby={titleError ? "book-title-error" : undefined}
              class="mt-2 w-full rounded-[6px] border bg-transparent px-3 py-2 text-[16px] shadow-none {focus}"
              style="border-color: {titleError ? ink : line}; color: {ink}; outline-color: {ink}"
            />
            {#if titleError}
              <p id="book-title-error" class="mt-2 flex items-center gap-1 text-[13px]">
                <Icon name="AlertCircle" class="h-3.5 w-3.5" aria-hidden="true" />{titleError}
              </p>
            {/if}
          </div>
          <div class="min-w-0">
            <Label for="book-author" class="block text-[13px] font-medium">Author</Label>
            <Input
              id="book-author"
              bind:value={author}
              placeholder="Han Kang"
              aria-describedby={authorError ? "book-author-error" : undefined}
              class="mt-2 w-full rounded-[6px] border bg-transparent px-3 py-2 text-[16px] shadow-none {focus}"
              style="border-color: {authorError ? ink : line}; color: {ink}; outline-color: {ink}"
            />
            {#if authorError}
              <p id="book-author-error" class="mt-2 flex items-center gap-1 text-[13px]">
                <Icon name="AlertCircle" class="h-3.5 w-3.5" aria-hidden="true" />{authorError}
              </p>
            {/if}
          </div>
          <div class="flex items-end">
            <Button
              type="submit"
              disabled={adding}
              class="mt-2 min-h-[44px] w-full rounded-full px-6 text-[14px] transition-opacity duration-200 hover:opacity-80 disabled:cursor-not-allowed disabled:opacity-80 motion-reduce:transition-none sm:w-auto {focus}"
              style="background: {ink}; color: {paper}; outline-color: {ink}"
            >
              <Icon name="Plus" class="mr-1 h-4 w-4" aria-hidden="true" />
              {adding ? "Adding…" : "Add to shelf"}
            </Button>
          </div>
        </form>

        {#if formNotice}
          <p class="mt-4 flex items-center gap-2 text-[14px]">
            <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />{formNotice}
          </p>
        {/if}
      </CardContent>
    </Card>

    <div aria-live="polite" class="min-h-[8px]">
      {#if toggleError}
        <p
          class="mt-6 flex items-center gap-2 rounded-[6px] border px-4 py-3 text-[14px]"
          style="border-color: {line}"
        >
          <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
          <span class="flex-1">{toggleError}</span>
        </p>
      {/if}
      {#if deleteError}
        <p
          class="mt-6 flex items-center gap-2 rounded-[6px] border px-4 py-3 text-[14px]"
          style="border-color: {line}"
        >
          <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
          <span class="flex-1">{deleteError}</span>
        </p>
      {/if}
      {#if loadError}
        <p
          class="mt-6 flex items-center gap-2 rounded-[6px] border px-4 py-3 text-[14px]"
          style="border-color: {line}"
        >
          <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
          <span class="flex-1">{loadError}</span>
          <Button
            type="button"
            onclick={refresh}
            class="min-h-[44px] rounded-full border bg-transparent px-5 text-[14px] transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
            style="border-color: {line}; color: {ink}; outline-color: {ink}">Try again</Button
          >
        </p>
      {/if}
      {#if flash}
        <p
          class="mt-6 flex items-center gap-2 rounded-[6px] border px-4 py-3 text-[14px] transition-opacity duration-200 motion-reduce:transition-none"
          style="border-color: {line}; background: {tint}"
        >
          <Icon name="CheckCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
          <span class="flex-1">{flash}</span>
          <button
            type="button"
            onclick={() => (flash = "")}
            aria-label="Dismiss this message"
            class="-my-2 flex h-11 w-11 items-center justify-center rounded-full transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
            style="outline-color: {ink}"
          >
            <Icon name="X" class="h-4 w-4" aria-hidden="true" />
          </button>
        </p>
      {/if}
    </div>

    <section class="mt-10" aria-labelledby="books-heading">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <h2 id="books-heading" class="text-[18px]" style="font-family: {brand.fontHeading}">
          Books, newest first
        </h2>
        <Button
          type="button"
          onclick={refresh}
          disabled={loading}
          class="min-h-[44px] rounded-full border bg-transparent px-5 text-[14px] transition-opacity duration-200 hover:opacity-60 disabled:opacity-50 motion-reduce:transition-none {focus}"
          style="border-color: {line}; color: {ink}; outline-color: {ink}"
        >
          <Icon name="Clock" class="mr-1 h-4 w-4" aria-hidden="true" />
          {loading ? "Refreshing" : "Refresh list"}
        </Button>
      </div>

      <div class="mt-4">
        <Tabs tabs={filters} bind:value={filter} />
      </div>
      <p class="mt-3 text-[13px]" style="color: {muted}; {num}">{countLine}</p>

      {#if loading}
        <ul class="mt-2">
          {#each [0, 1, 2, 3] as row (row)}
            <li class="border-t py-6" style="border-color: {line}">
              <div class="flex animate-pulse items-center gap-4 motion-reduce:animate-none">
                <span class="h-10 w-[3px] rounded-[1px]" style="background: {tint}"></span>
                <span class="flex-1">
                  <span class="block h-4 w-48 rounded-[4px]" style="background: rgba(23,23,23,0.08)"
                  ></span>
                  <span class="mt-2 block h-3 w-32 rounded-[4px]" style="background: {tint}"></span>
                </span>
                <span class="h-8 w-24 rounded-full" style="background: {tint}"></span>
              </div>
            </li>
          {/each}
        </ul>
      {:else if visible.length === 0}
        <div class="mt-6 rounded-[6px] border px-6 py-10" style="border-color: {line}">
          {#if books.length === 0}
            <Empty
              title="No books yet"
              description="This shelf has no books yet. Add a title and author above and it appears here first."
            >
              {#snippet action()}
                <Button
                  type="button"
                  onclick={focusTitle}
                  class="min-h-[44px] rounded-full px-6 text-[14px] transition-opacity duration-200 hover:opacity-80 motion-reduce:transition-none {focus}"
                  style="background: {ink}; color: {paper}; outline-color: {ink}">Add a book</Button
                >
              {/snippet}
            </Empty>
          {:else if filter === "read"}
            <Empty
              title="None of these are read yet"
              description="Mark a book as read on the All view and it shows up here."
            >
              {#snippet action()}
                <Button
                  type="button"
                  onclick={() => (filter = "all")}
                  class="min-h-[44px] rounded-full border bg-transparent px-6 text-[14px] transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
                  style="border-color: {line}; color: {ink}; outline-color: {ink}"
                  >Show all books</Button
                >
              {/snippet}
            </Empty>
          {:else}
            <Empty
              title="Every recent book is read"
              description="Nothing on this part of the shelf is waiting. Add a book above to start the next one."
            >
              {#snippet action()}
                <Button
                  type="button"
                  onclick={() => (filter = "all")}
                  class="min-h-[44px] rounded-full border bg-transparent px-6 text-[14px] transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
                  style="border-color: {line}; color: {ink}; outline-color: {ink}"
                  >Show all books</Button
                >
              {/snippet}
            </Empty>
          {/if}
        </div>
      {:else}
        <ul class="mt-2">
          {#each visible as b (b.id)}
            <li class="border-t" style="border-color: {line}">
              {#if editingId === b.id}
                <form onsubmit={saveEdit} novalidate class="py-6">
                  <div class="grid gap-4 sm:grid-cols-2">
                    <div>
                      <Label for="edit-title-{b.id}" class="block text-[13px] font-medium"
                        >Title</Label
                      >
                      <Input
                        id="edit-title-{b.id}"
                        bind:value={editTitle}
                        class="mt-2 w-full rounded-[6px] border bg-transparent px-3 py-2 text-[16px] shadow-none {focus}"
                        style="border-color: {editError && !editTitle.trim()
                          ? ink
                          : line}; color: {ink}; outline-color: {ink}"
                      />
                    </div>
                    <div>
                      <Label for="edit-author-{b.id}" class="block text-[13px] font-medium"
                        >Author</Label
                      >
                      <Input
                        id="edit-author-{b.id}"
                        bind:value={editAuthor}
                        class="mt-2 w-full rounded-[6px] border bg-transparent px-3 py-2 text-[16px] shadow-none {focus}"
                        style="border-color: {editError && !editAuthor.trim()
                          ? ink
                          : line}; color: {ink}; outline-color: {ink}"
                      />
                    </div>
                  </div>
                  {#if editError}
                    <p class="mt-3 flex items-center gap-1 text-[13px]">
                      <Icon name="AlertCircle" class="h-3.5 w-3.5" aria-hidden="true" />{editError}
                    </p>
                  {/if}
                  <div class="mt-4 flex flex-wrap gap-2">
                    <Button
                      type="submit"
                      disabled={saving}
                      class="min-h-[44px] rounded-full px-6 text-[14px] transition-opacity duration-200 hover:opacity-80 disabled:opacity-50 motion-reduce:transition-none {focus}"
                      style="background: {ink}; color: {paper}; outline-color: {ink}"
                      >{saving ? "Saving…" : "Save changes"}</Button
                    >
                    <Button
                      type="button"
                      onclick={() => (editingId = null)}
                      disabled={saving}
                      class="min-h-[44px] rounded-full border bg-transparent px-6 text-[14px] transition-opacity duration-200 hover:opacity-60 disabled:opacity-50 motion-reduce:transition-none {focus}"
                      style="border-color: {line}; color: {ink}; outline-color: {ink}"
                      >Cancel</Button
                    >
                  </div>
                </form>
              {:else}
                <div class="flex flex-wrap items-start gap-4 py-6">
                  <span
                    aria-hidden="true"
                    class="mt-1 h-10 w-[3px] shrink-0 rounded-[1px] transition-colors duration-200 motion-reduce:transition-none"
                    style="background: {b.is_read ? ink : 'rgba(23, 23, 23, 0.15)'}"
                  ></span>
                  <div class="min-w-0 flex-1">
                    <p class="text-[16px] leading-snug">{b.title}</p>
                    <p class="mt-1 text-[14px]" style="color: {muted}">{b.author}</p>
                  </div>
                  <div class="flex flex-wrap items-center gap-2">
                    {#if b.is_read}
                      <span
                        class="inline-flex items-center gap-1 rounded-full px-3 py-1 text-[13px]"
                        style="background: {ink}; color: {paper}"
                      >
                        <Icon name="Check" class="h-3.5 w-3.5" aria-hidden="true" />Read
                      </span>
                    {:else}
                      <span
                        class="inline-flex items-center gap-1 rounded-full border px-3 py-1 text-[13px]"
                        style="border-color: {line}; color: {muted}">Not read</span
                      >
                    {/if}
                    <Button
                      type="button"
                      onclick={() => toggleRead(b.id)}
                      disabled={togglingId === b.id}
                      aria-label={b.is_read
                        ? `Mark "${b.title}" as not read`
                        : `Mark "${b.title}" as read`}
                      class="min-h-[44px] rounded-full border bg-transparent px-4 text-[13px] transition-opacity duration-200 hover:opacity-60 disabled:opacity-50 motion-reduce:transition-none {focus}"
                      style="border-color: {line}; color: {ink}; outline-color: {ink}"
                    >
                      {b.is_read ? "Mark not read" : "Mark read"}
                    </Button>
                    <Button
                      type="button"
                      onclick={() => startEdit(b)}
                      aria-label={`Edit "${b.title}"`}
                      class="flex h-11 w-11 items-center justify-center rounded-full border bg-transparent p-0 transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
                      style="border-color: {line}; color: {ink}; outline-color: {ink}"
                    >
                      <Icon name="Edit" class="h-4 w-4" aria-hidden="true" />
                    </Button>
                    <Button
                      type="button"
                      onclick={() => {
                        editingId = null;
                        confirmId = confirmId === b.id ? null : b.id;
                      }}
                      aria-label={`Delete "${b.title}"`}
                      aria-expanded={confirmId === b.id}
                      class="flex h-11 w-11 items-center justify-center rounded-full border bg-transparent p-0 transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
                      style="border-color: {line}; color: {ink}; outline-color: {ink}"
                    >
                      <Icon name="Trash" class="h-4 w-4" aria-hidden="true" />
                    </Button>
                  </div>
                </div>

                {#if confirmId === b.id}
                  <div
                    role="alertdialog"
                    aria-label={`Confirm deleting "${b.title}"`}
                    class="mb-6 flex flex-wrap items-center justify-between gap-4 rounded-[6px] border px-4 py-3 text-[14px] transition-opacity duration-200 motion-reduce:transition-none"
                    style="border-color: {line}; background: {tint}"
                  >
                    <p>Delete "{b.title}" by {b.author}? It leaves this shelf for good.</p>
                    <span class="flex gap-2">
                      <Button
                        type="button"
                        onclick={() => (confirmId = null)}
                        class="min-h-[44px] rounded-full border bg-transparent px-5 text-[13px] transition-opacity duration-200 hover:opacity-60 motion-reduce:transition-none {focus}"
                        style="border-color: {line}; color: {ink}; outline-color: {ink}"
                        >Keep it</Button
                      >
                      <Button
                        type="button"
                        onclick={() => removeBook(b.id)}
                        disabled={deletingId === b.id}
                        class="min-h-[44px] rounded-full px-5 text-[13px] transition-opacity duration-200 hover:opacity-80 disabled:opacity-50 motion-reduce:transition-none {focus}"
                        style="background: {ink}; color: {paper}; outline-color: {ink}"
                        >{deletingId === b.id ? "Deleting…" : "Delete book"}</Button
                      >
                    </span>
                  </div>
                {/if}
              {/if}
            </li>
          {/each}
        </ul>
      {/if}
    </section>

    <footer class="mt-10 border-t pt-6" style="border-color: {line}">
      <p class="text-[13px]" style="color: {muted}">
        Only you can see {shelf.name}. book svelte flask keeps every shelf private to its owner.
      </p>
    </footer>
  {/if}
</div>
