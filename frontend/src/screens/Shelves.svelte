<script>
  /* eslint-disable @typescript-eslint/no-unused-vars -- generated imports, matched generously */
  import { Badge, Button, Empty, Icon, Input, Label } from "@/lib/ui";
  import { brand } from "@/lib/brand";
  import { useNavigate } from "@/lib/navigate";
  import { api } from "@/api/client";
  import { clearSessionToken } from "@/lib/api";

  const navigate = useNavigate();

  const MAX_BOOKS_PER_SHELF = 50;
  const accountEmail = "susan.raya@quorq.ai";

  const line = brand.neutralColor + "3d";
  const faint = brand.neutralColor + "1f";
  const tint = brand.primaryColor + "0d";

  // Loaded from GET /shelves: only the signed-in person's own shelves (AC-010). The
  // server returns id and name only; the other fields are kept so the rest of the
  // screen (created locally, not yet backed by the API) keeps working unchanged.
  let shelves = $state([]);

  let newName = $state("");
  let createError = $state("");
  let query = $state("");
  let notice = $state("");
  let editingId = $state(null);
  let editName = $state("");
  let editError = $state("");
  let confirmId = $state(null);
  let deleting = $state(false);
  let deleteError = $state("");
  let loading = $state(true);
  let sync = $state("ok");
  let lastSynced = $state("");
  let justCreatedId = $state(null);
  let signingOut = $state(false);
  let creating = $state(false);
  let renaming = $state(false);

  const visible = $derived(
    shelves.filter((s) => s.name.toLowerCase().includes(query.trim().toLowerCase())),
  );
  const totalBooks = $derived(shelves.reduce((n, s) => n + s.books, 0));

  async function createShelf(event) {
    event.preventDefault();
    const name = newName.trim();
    // AC-015: an empty name, or one over 100 characters, is refused before any call.
    if (!name) {
      createError = "Give the shelf a name. An empty name will not save.";
      return;
    }
    if (name.length > 100) {
      createError = "That name is " + name.length + " characters. Shelf names are at most 100.";
      return;
    }
    creating = true;
    createError = "";
    try {
      const { data, error } = await api.POST("/shelves", { body: { name } });
      if (error) {
        // AC-014: the server is the source of truth for whether the name is taken.
        createError =
          error.error === "shelf_name_taken"
            ? 'That name is taken. You already have a shelf called "' + name + '".'
            : error.message || "The shelf could not be created. Try again.";
        return;
      }
      // AC-013 / AC-016: a uniquely named shelf is created with no cap on how many exist.
      const shelf = { id: data.id, name: data.name, created: "", books: 0, read: 0 };
      shelves = [shelf, ...shelves];
      justCreatedId = shelf.id;
      createError = "";
      newName = "";
      query = "";
      notice = '"' + name + '" is on your list. Open it to add the first book.';
      setTimeout(() => (justCreatedId = null), 1400);
    } catch {
      createError = "The shelf could not be created. Try again.";
    } finally {
      creating = false;
    }
  }

  function startRename(shelf) {
    editingId = shelf.id;
    editName = shelf.name;
    editError = "";
    confirmId = null;
    notice = "";
  }

  async function saveRename(event, shelf) {
    event.preventDefault();
    const name = editName.trim();
    // AC-019: an empty name, or one over 100 characters, is refused before any call.
    if (!name) {
      editError = "Give the shelf a name. An empty name will not save.";
      return;
    }
    if (name.length > 100) {
      editError = "That name is " + name.length + " characters. Shelf names are at most 100.";
      return;
    }
    renaming = true;
    editError = "";
    try {
      const { data, error } = await api.PATCH("/shelves/{shelf_id}", {
        params: { path: { shelf_id: shelf.id } },
        body: { name },
      });
      if (error) {
        // AC-018: the server is the source of truth for whether the name is taken.
        editError =
          error.error === "shelf_name_taken"
            ? 'That name is taken. You already have a shelf called "' + name + '".'
            : error.message || "The shelf could not be renamed. Try again.";
        return;
      }
      // AC-017: the shelf's name is updated once it is unique and within the length limit.
      const was = shelf.name;
      shelves = shelves.map((s) => (s.id === shelf.id ? { ...s, name: data.name } : s));
      notice = '"' + was + '" is now called "' + data.name + '".';
      editingId = null;
      editError = "";
    } catch {
      editError = "The shelf could not be renamed. Try again.";
    } finally {
      renaming = false;
    }
  }

  async function removeShelf(shelf) {
    deleting = true;
    deleteError = "";
    try {
      const { error } = await api.DELETE("/shelves/{shelf_id}", {
        params: { path: { shelf_id: shelf.id } },
      });
      if (error) {
        // AC-021: once the shelf is gone, trying to reach it again is "not found".
        deleteError =
          error.error === "not_found"
            ? "That shelf no longer exists. It may already have been deleted."
            : error.message || "The shelf could not be deleted. Try again.";
        return;
      }
      // AC-020: the shelf and every book on it are removed together.
      shelves = shelves.filter((s) => s.id !== shelf.id);
      confirmId = null;
      deleteError = "";
      notice =
        'Deleted "' +
        shelf.name +
        '"' +
        (shelf.books ? " and the " + shelf.books + " books on it." : ".");
    } catch {
      deleteError = "The shelf could not be deleted. Try again.";
    } finally {
      deleting = false;
    }
  }

  async function refresh() {
    loading = true;
    notice = "";
    try {
      const { data, error } = await api.GET("/shelves");
      if (error) {
        sync = "stale";
        return;
      }
      // Only the signed-in person's own shelves come back here (AC-010); the server
      // does not yet carry the created-date or book-count fields this screen shows,
      // so they default until a later endpoint adds them.
      shelves = data.shelves.map((s) => ({
        id: s.id,
        name: s.name,
        created: "",
        books: 0,
        read: 0,
      }));
      sync = "ok";
      lastSynced = "just now";
    } catch {
      sync = "stale";
    } finally {
      loading = false;
    }
  }

  $effect(() => {
    refresh();
  });

  function focusNameField() {
    const el = document.getElementById("new-shelf-name");
    if (el) el.focus();
  }

  async function signOut() {
    signingOut = true;
    await api.POST("/auth/logout");
    clearSessionToken();
    signingOut = false;
    navigate("sign-in");
  }
</script>

<div
  class="min-h-screen"
  style="background-color: {brand.backgroundColor}; color: {brand.primaryColor}; font-family: {brand.fontBody};"
>
  <div class="mx-auto w-full max-w-[1024px] px-6 py-10">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <h1 class="text-[24px] leading-tight" style="font-family: {brand.fontHeading};">
          My shelves
        </h1>
        <p class="mt-2 text-[14px] leading-relaxed" style="color: {brand.neutralColor};">
          Signed in as {accountEmail}. These are your shelves only, and no one else can reach them.
        </p>
      </div>
      <div class="flex items-center gap-2">
        <Button
          onclick={refresh}
          disabled={loading}
          class="h-11 rounded-full border px-4 text-[14px] transition-colors duration-200 ease-in-out disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
          style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
        >
          {loading ? "Refreshing" : "Refresh"}
        </Button>
        <Button
          onclick={signOut}
          disabled={signingOut}
          class="h-11 rounded-full border px-4 text-[14px] transition-colors duration-200 ease-in-out disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
          style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
        >
          {signingOut ? "Signing out" : "Sign out"}
        </Button>
      </div>
    </div>

    <section
      class="mt-10 border p-6"
      style="border-color: {line}; border-radius: 6px; background-color: {brand.backgroundColor};"
      aria-labelledby="new-shelf-heading"
    >
      <h2 id="new-shelf-heading" class="text-[21px]" style="font-family: {brand.fontHeading};">
        Start a new shelf
      </h2>
      <form class="mt-4" onsubmit={createShelf} novalidate>
        <div class="flex flex-wrap items-end gap-4">
          <div class="min-w-[240px] flex-1">
            <Label for="new-shelf-name" class="text-[13px] font-medium">Shelf name</Label>
            <p class="mt-1 text-[13px]" style="color: {brand.neutralColor};">
              Up to 100 characters, and different from your other shelf names.
            </p>
            <Input
              id="new-shelf-name"
              bind:value={newName}
              placeholder="Winter re-reads"
              aria-invalid={createError ? "true" : "false"}
              aria-describedby={createError ? "new-shelf-error" : "new-shelf-count"}
              class="mt-2 h-11 w-full border px-3 text-[16px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
              style="border-color: {createError
                ? brand.primaryColor
                : line}; border-radius: 6px; background-color: {brand.backgroundColor}; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
            />
          </div>
          <Button
            type="submit"
            disabled={creating}
            class="h-11 rounded-full px-6 text-[14px] font-medium transition-opacity duration-200 ease-in-out hover:opacity-90 disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
            style="background-color: {brand.primaryColor}; color: {brand.backgroundColor}; outline-color: {brand.primaryColor};"
          >
            {creating ? "Creating" : "Create shelf"}
          </Button>
        </div>
        <div class="mt-2 flex flex-wrap items-start justify-between gap-2" aria-live="polite">
          {#if createError}
            <p id="new-shelf-error" class="flex items-start gap-2 text-[13px] font-medium">
              <Icon name="AlertCircle" class="mt-px h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{createError}</span>
            </p>
          {:else}
            <span class="text-[13px]" style="color: {brand.neutralColor};">
              No limit on how many shelves you keep.
            </span>
          {/if}
          <span
            id="new-shelf-count"
            class="tabular-nums text-[13px]"
            style="color: {newName.length > 100 ? brand.primaryColor : brand.neutralColor};"
          >
            {newName.length}/100
          </span>
        </div>
      </form>
    </section>

    <div aria-live="polite">
      {#if notice}
        <div
          class="mt-4 flex items-start gap-3 border px-4 py-3 text-[14px] transition-opacity duration-300 ease-in-out motion-reduce:transition-none"
          style="border-color: {line}; border-radius: 6px; background-color: {tint};"
        >
          <Icon name="CheckCircle" class="mt-px h-4 w-4 shrink-0" aria-hidden="true" />
          <p class="flex-1">{notice}</p>
          <button
            type="button"
            aria-label="Dismiss this message"
            onclick={() => (notice = "")}
            class="-m-2 grid h-11 w-11 place-items-center rounded-full transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
            style="outline-color: {brand.primaryColor};"
          >
            <Icon name="X" class="h-4 w-4" aria-hidden="true" />
          </button>
        </div>
      {/if}

      {#if sync === "stale"}
        <div
          class="mt-4 flex flex-wrap items-center gap-3 border border-dashed px-4 py-3 text-[14px]"
          style="border-color: {brand.neutralColor}; border-radius: 6px;"
        >
          <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
          <p class="flex-1">
            {lastSynced
              ? "The server did not answer the last refresh. This is your list as it stood at " +
                lastSynced +
                ", and nothing you typed has been lost."
              : "The server did not answer. Your shelves could not be loaded."}
          </p>
          <Button
            onclick={refresh}
            class="h-11 rounded-full border px-4 text-[14px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
            style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
          >
            Try again
          </Button>
        </div>
      {/if}
    </div>

    <section class="mt-10" aria-labelledby="shelves-heading">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 id="shelves-heading" class="text-[21px]" style="font-family: {brand.fontHeading};">
            Your shelves
          </h2>
          <p class="mt-1 tabular-nums text-[13px]" style="color: {brand.neutralColor};">
            {shelves.length} shelves, {totalBooks} books
          </p>
        </div>
        <div class="w-full sm:w-[260px]">
          <Label for="shelf-search" class="sr-only">Search your shelves by name</Label>
          <div class="relative">
            <Icon
              name="Search"
              class="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2"
              aria-hidden="true"
            />
            <Input
              id="shelf-search"
              bind:value={query}
              placeholder="Search shelf names"
              class="h-11 w-full border pl-9 pr-3 text-[14px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
              style="border-color: {line}; border-radius: 6px; background-color: {brand.backgroundColor}; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
            />
          </div>
        </div>
      </div>

      {#if loading}
        <ul class="mt-6" aria-label="Loading your shelves">
          {#each [0, 1, 2, 3] as row (row)}
            <li
              class="flex items-center justify-between gap-4 border-t py-5 first:border-t-0"
              style="border-color: {line};"
            >
              <div class="flex-1 space-y-2">
                <div
                  class="h-4 w-48 animate-pulse rounded motion-reduce:animate-none"
                  style="background-color: {faint};"
                ></div>
                <div
                  class="h-3 w-64 animate-pulse rounded motion-reduce:animate-none"
                  style="background-color: {faint};"
                ></div>
              </div>
              <div
                class="h-4 w-24 animate-pulse rounded-full motion-reduce:animate-none"
                style="background-color: {faint};"
              ></div>
            </li>
          {/each}
        </ul>
      {:else if shelves.length === 0}
        <div
          class="mt-6 border border-dashed py-6"
          style="border-color: {line}; border-radius: 6px;"
        >
          <Empty
            title="Nothing on the shelf list yet"
            description="Shelves are how you group books: one for fiction, one for what you borrowed, one for the trip. Name the first one and it shows up here."
          >
            {#snippet action()}
              <Button
                onclick={focusNameField}
                class="h-11 rounded-full px-6 text-[14px] font-medium transition-opacity duration-200 ease-in-out hover:opacity-90 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                style="background-color: {brand.primaryColor}; color: {brand.backgroundColor}; outline-color: {brand.primaryColor};"
              >
                Name your first shelf
              </Button>
            {/snippet}
          </Empty>
        </div>
      {:else if visible.length === 0}
        <div
          class="mt-6 border border-dashed py-6"
          style="border-color: {line}; border-radius: 6px;"
        >
          <Empty
            title={'No shelf called "' + query.trim() + '"'}
            description="None of your shelf names contain that text. Clear the search to see all of them, or create a shelf with this name."
          >
            {#snippet action()}
              <Button
                onclick={() => (query = "")}
                class="h-11 rounded-full border px-5 text-[14px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
              >
                Clear search
              </Button>
            {/snippet}
          </Empty>
        </div>
      {:else}
        <ul class="mt-4">
          {#each visible as shelf (shelf.id)}
            <li
              class="border-t transition-colors duration-300 ease-in-out first:border-t-0 motion-reduce:transition-none"
              style="border-color: {line}; background-color: {justCreatedId === shelf.id
                ? tint
                : 'transparent'};"
            >
              {#if editingId === shelf.id}
                <form class="px-2 py-5" onsubmit={(e) => saveRename(e, shelf)} novalidate>
                  <Label for={"rename-" + shelf.id} class="text-[13px] font-medium">
                    New name for "{shelf.name}"
                  </Label>
                  <div class="mt-2 flex flex-wrap items-center gap-3">
                    <Input
                      id={"rename-" + shelf.id}
                      bind:value={editName}
                      aria-invalid={editError ? "true" : "false"}
                      aria-describedby={editError ? "rename-error-" + shelf.id : undefined}
                      class="h-11 min-w-[220px] flex-1 border px-3 text-[16px] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="border-color: {editError
                        ? brand.primaryColor
                        : line}; border-radius: 6px; background-color: {brand.backgroundColor}; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
                    />
                    <Button
                      type="submit"
                      disabled={renaming}
                      class="h-11 rounded-full px-5 text-[14px] font-medium transition-opacity duration-200 ease-in-out hover:opacity-90 disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="background-color: {brand.primaryColor}; color: {brand.backgroundColor}; outline-color: {brand.primaryColor};"
                    >
                      {renaming ? "Saving" : "Save name"}
                    </Button>
                    <Button
                      onclick={() => {
                        editingId = null;
                        editError = "";
                      }}
                      class="h-11 rounded-full border px-5 text-[14px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
                    >
                      Cancel
                    </Button>
                  </div>
                  <div class="mt-2 flex flex-wrap justify-between gap-2" aria-live="polite">
                    {#if editError}
                      <p
                        id={"rename-error-" + shelf.id}
                        class="flex items-start gap-2 text-[13px] font-medium"
                      >
                        <Icon
                          name="AlertCircle"
                          class="mt-px h-4 w-4 shrink-0"
                          aria-hidden="true"
                        />
                        <span>{editError}</span>
                      </p>
                    {:else}
                      <span class="text-[13px]" style="color: {brand.neutralColor};">
                        The books on this shelf stay where they are.
                      </span>
                    {/if}
                    <span class="tabular-nums text-[13px]" style="color: {brand.neutralColor};">
                      {editName.length}/100
                    </span>
                  </div>
                </form>
              {:else if confirmId === shelf.id}
                <div class="px-2 py-5">
                  <div class="flex flex-wrap items-center gap-4">
                    <p class="min-w-[240px] flex-1 text-[14px]">
                      Delete "{shelf.name}"{shelf.books
                        ? " and the " + shelf.books + " books on it"
                        : ""}? This cannot be undone.
                    </p>
                    <Button
                      onclick={() => removeShelf(shelf)}
                      disabled={deleting}
                      class="h-11 rounded-full px-5 text-[14px] font-medium transition-opacity duration-200 ease-in-out hover:opacity-90 disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="background-color: {brand.primaryColor}; color: {brand.backgroundColor}; outline-color: {brand.primaryColor};"
                    >
                      {deleting ? "Deleting" : "Yes, delete shelf"}
                    </Button>
                    <Button
                      onclick={() => {
                        confirmId = null;
                        deleteError = "";
                      }}
                      class="h-11 rounded-full border px-5 text-[14px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
                    >
                      Keep it
                    </Button>
                  </div>
                  {#if deleteError}
                    <p
                      class="mt-2 flex items-start gap-2 text-[13px] font-medium"
                      aria-live="polite"
                    >
                      <Icon name="AlertCircle" class="mt-px h-4 w-4 shrink-0" aria-hidden="true" />
                      <span>{deleteError}</span>
                    </p>
                  {/if}
                </div>
              {:else}
                <div class="flex flex-wrap items-center gap-4 px-2 py-4">
                  <div class="min-w-[200px] flex-1">
                    <button
                      type="button"
                      onclick={() => navigate("shelf-detail")}
                      class="flex items-center gap-2 text-left text-[16px] font-medium underline-offset-4 transition-colors duration-200 ease-in-out hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="outline-color: {brand.primaryColor};"
                    >
                      {shelf.name}
                      <Icon name="ChevronRight" class="h-4 w-4" aria-hidden="true" />
                    </button>
                    <p
                      class="mt-1 flex flex-wrap items-center gap-2 tabular-nums text-[13px]"
                      style="color: {brand.neutralColor};"
                    >
                      <span>Added {shelf.created}</span>
                      <span aria-hidden="true">/</span>
                      <span>
                        {shelf.books} of {MAX_BOOKS_PER_SHELF} books, {shelf.read} read
                      </span>
                      {#if shelf.books === MAX_BOOKS_PER_SHELF}
                        <Badge
                          class="rounded-full border px-2 py-0.5 text-[13px] font-medium"
                          style="border-color: {brand.primaryColor}; color: {brand.primaryColor};"
                        >
                          Shelf full
                        </Badge>
                      {:else if shelf.books === 0}
                        <Badge
                          class="rounded-full border px-2 py-0.5 text-[13px]"
                          style="border-color: {line}; color: {brand.neutralColor};"
                        >
                          No books yet
                        </Badge>
                      {/if}
                    </p>
                  </div>

                  <span class="hidden items-end gap-px md:flex" aria-hidden="true">
                    {#each Array(MAX_BOOKS_PER_SHELF) as _, i}
                      <span
                        class="w-[2px]"
                        style="height: {i < shelf.books
                          ? i % 3 === 0
                            ? '18px'
                            : '14px'
                          : '8px'}; background-color: {i < shelf.read
                          ? brand.primaryColor
                          : i < shelf.books
                            ? brand.neutralColor
                            : faint};"
                      ></span>
                    {/each}
                  </span>

                  <div class="flex items-center gap-2">
                    <Button
                      onclick={() => startRename(shelf)}
                      class="h-11 rounded-full border px-4 text-[14px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
                    >
                      Rename
                    </Button>
                    <Button
                      onclick={() => {
                        confirmId = shelf.id;
                        editingId = null;
                        notice = "";
                        deleteError = "";
                      }}
                      class="h-11 rounded-full border px-4 text-[14px] transition-colors duration-200 ease-in-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
                      style="border-color: {line}; background-color: transparent; color: {brand.primaryColor}; outline-color: {brand.primaryColor};"
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              {/if}
            </li>
          {/each}
        </ul>
      {/if}
    </section>

    <footer
      class="mt-10 border-t pt-6 text-[13px] leading-relaxed"
      style="border-color: {line}; color: {brand.neutralColor};"
    >
      <p>
        book svelte flask. Every shelf and book here belongs to {accountEmail} alone. Each shelf holds
        up to {MAX_BOOKS_PER_SHELF} books.{lastSynced ? " Synced just now." : ""}
      </p>
    </footer>
  </div>
</div>
