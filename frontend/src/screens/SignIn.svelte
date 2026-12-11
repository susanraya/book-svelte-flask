<script>
  import { Button, Card, CardContent, Icon, Input, Label, Tabs } from "@/lib/ui";
  import { brand } from "@/lib/brand";
  import { useNavigate } from "@/lib/navigate";
  import { sessionGuard } from "@/lib/router.svelte";
  import { api } from "@/api/client";
  import { setSessionToken } from "@/lib/api";

  const navigate = useNavigate();

  const hairline = brand.neutralColor + "38";
  const tint = brand.neutralColor + "0f";

  const emailShape = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

  const tabs = [
    { key: "signin", label: "Sign in" },
    { key: "signup", label: "Create account" },
  ];

  // Signature motif: a row of spines standing on a shelf.
  const spines = [
    { h: 20, w: 6, o: 0.2 },
    { h: 27, w: 4, o: 0.32 },
    { h: 16, w: 9, o: 1 },
    { h: 24, w: 5, o: 0.24 },
    { h: 12, w: 6, o: 0.4 },
    { h: 22, w: 4, o: 0.2 },
    { h: 18, w: 7, o: 0.3 },
  ];

  let mode = $state("signin");
  let ready = $state(false);
  // Shown only when the router sent this visitor here in place of a protected page or
  // action (AC-008, AC-009) -- not when sign-in is where they chose to be.
  let noticeOpen = $state(sessionGuard.redirected);
  let status = $state("idle"); // idle | submitting | done
  let formError = $state(null);
  let errors = $state({});

  let email = $state("susan.raya@quorq.ai");
  let password = $state("");
  let newEmail = $state("");
  let newPassword = $state("");

  let lastMode = "signin";

  $effect(() => {
    ready = true;
  });

  $effect(() => {
    if (mode !== lastMode) {
      lastMode = mode;
      errors = {};
      formError = null;
      status = "idle";
    }
  });

  function openShelves() {
    navigate("shelves");
  }

  async function submitSignIn(event) {
    event.preventDefault();
    const value = email.trim();
    const next = {};
    if (!value) next.email = "Enter the email on your account.";
    else if (!emailShape.test(value)) next.email = "Enter an address like name@domain.com.";
    if (!password) next.password = "Enter your password.";
    errors = next;
    formError = null;
    if (Object.keys(next).length > 0) return;

    status = "submitting";
    const { data, error } = await api.POST("/auth/login", {
      body: { email: value, password },
    });

    if (error) {
      status = "idle";
      formError = {
        title: "Email or password is not correct",
        detail: "Check both and try again. We do not say which of the two was wrong.",
      };
      return;
    }

    setSessionToken(data.session_token);
    status = "done";
    setTimeout(openShelves, 900);
  }

  async function submitSignUp(event) {
    event.preventDefault();
    const value = newEmail.trim();
    const next = {};
    if (!value) next.newEmail = "Enter an email address.";
    else if (!emailShape.test(value)) next.newEmail = "Enter an address like name@domain.com.";
    if (!newPassword) next.newPassword = "Choose a password.";
    errors = next;
    formError = null;
    if (!value || !newPassword) {
      formError = {
        title: "Email and password are required",
        detail: "Both fields are needed before an account can be created.",
      };
      return;
    }
    if (Object.keys(next).length > 0) return;

    status = "submitting";
    const { data, error } = await api.POST("/auth/signup", {
      body: { email: value, password: newPassword },
    });

    if (error) {
      status = "idle";
      const message = "message" in error ? error.message : "That email is already registered.";
      if (message.toLowerCase().includes("required")) {
        formError = {
          title: "Email and password are required",
          detail: "Both fields are needed before an account can be created.",
        };
      } else {
        formError = {
          title: "That email is already registered",
          detail: "Sign in with it instead, or create the account on another address.",
          action: "Sign in with this email",
        };
      }
      return;
    }

    setSessionToken(data.session_token);
    status = "done";
    setTimeout(openShelves, 900);
  }

  function useExistingEmail() {
    email = newEmail.trim();
    password = "";
    mode = "signin";
  }
</script>

<div
  class="flex min-h-screen flex-col"
  style="background-color: {brand.backgroundColor}; color: {brand.primaryColor}; font-family: {brand.fontBody}; font-variant-numeric: tabular-nums;"
>
  <header class="border-b" style="border-color: {hairline};">
    <div class="mx-auto flex w-full max-w-[1024px] items-center justify-between px-6 py-4">
      <p class="text-[18px] leading-none" style="font-family: {brand.fontHeading};">
        book svelte flask
      </p>
      <Button
        class="rounded-full border px-4 py-2 text-[14px] transition-colors duration-200 ease-in-out hover:bg-black/5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
        style="border-color: {hairline}; color: {brand.primaryColor}; --tw-ring-color: {brand.primaryColor};"
        onclick={() => (mode = mode === "signin" ? "signup" : "signin")}
      >
        {mode === "signin" ? "Create account" : "Sign in"}
      </Button>
    </div>
  </header>

  <main class="mx-auto w-full max-w-[1024px] flex-1 px-6 pb-10 pt-10">
    <div
      class="mx-auto w-full max-w-[420px] transition-all duration-300 ease-in-out motion-reduce:transition-none"
      style="opacity: {ready ? 1 : 0}; transform: translateY({ready ? '0px' : '8px'});"
    >
      <div class="mb-6 inline-flex flex-col">
        <div class="flex h-8 items-end gap-1" aria-hidden="true">
          {#each spines as spine}
            <span
              class="block rounded-t-[4px]"
              style="height: {spine.h}px; width: {spine.w}px; background-color: {brand.primaryColor}; opacity: {spine.o};"
            ></span>
          {/each}
        </div>
        <span class="mt-1 block h-px w-[88px]" style="background-color: {brand.primaryColor};"
        ></span>
      </div>

      <h1 class="text-[24px] leading-tight" style="font-family: {brand.fontHeading};">
        {mode === "signin" ? "Sign in to your shelves" : "Start your bookshelf"}
      </h1>
      <p class="mt-2 max-w-[38ch] text-[14px] leading-relaxed" style="color: {brand.neutralColor};">
        {mode === "signin"
          ? "Your shelves and the books on them are visible only to your account."
          : "An email and a password is all it takes. Nothing is sent to you, no card is asked for."}
      </p>

      {#if noticeOpen && mode === "signin"}
        <div
          class="mt-6 flex items-start gap-3 rounded-[6px] border px-4 py-3 transition-opacity duration-200 ease-in-out motion-reduce:transition-none"
          style="border-color: {hairline}; background-color: {tint};"
        >
          <Icon name="Clock" class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <p class="flex-1 text-[13px] leading-relaxed" style="color: {brand.neutralColor};">
            That shelf is behind sign-in. Your session on this browser has ended, so the page was
            not opened.
          </p>
          <Button
            aria-label="Dismiss the session notice"
            class="-m-2 flex h-11 w-11 items-center justify-center rounded-full transition-colors duration-200 ease-in-out hover:bg-black/5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
            style="--tw-ring-color: {brand.primaryColor};"
            onclick={() => (noticeOpen = false)}
          >
            <Icon name="X" class="h-4 w-4" aria-hidden="true" />
          </Button>
        </div>
      {/if}

      <div class="mt-6">
        <Tabs {tabs} bind:value={mode} />
      </div>

      <Card
        class="mt-4 rounded-[6px] border shadow-none"
        style="border-color: {hairline}; background-color: {brand.backgroundColor};"
      >
        <CardContent class="p-6">
          {#if status === "done"}
            <div class="py-4 text-center">
              <span
                class="mx-auto flex h-12 w-12 items-center justify-center rounded-full"
                style="background-color: {brand.primaryColor}; color: {brand.backgroundColor};"
              >
                <Icon name="Check" class="h-5 w-5" aria-hidden="true" />
              </span>
              <h2 class="mt-4 text-[21px]" style="font-family: {brand.fontHeading};">
                {mode === "signin" ? "Signed in" : "Account created"}
              </h2>
              <p class="mt-2 text-[14px]" style="color: {brand.neutralColor};">
                Opening My shelves.
              </p>
              <Button
                class="mt-6 w-full rounded-[6px] px-4 py-3 text-[14px] font-medium transition-opacity duration-200 ease-in-out hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
                style="background-color: {brand.primaryColor}; color: {brand.backgroundColor}; --tw-ring-color: {brand.primaryColor};"
                onclick={openShelves}
              >
                Go to my shelves
              </Button>
            </div>
          {:else}
            {#if formError}
              <div
                role="alert"
                class="mb-6 flex items-start gap-3 rounded-[6px] border px-4 py-3"
                style="border-color: {brand.primaryColor}; background-color: {tint};"
              >
                <Icon name="AlertCircle" class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                <div class="flex-1">
                  <p class="text-[14px] font-medium">{formError.title}</p>
                  <p class="mt-1 text-[13px] leading-relaxed" style="color: {brand.neutralColor};">
                    {formError.detail}
                  </p>
                  {#if formError.action}
                    <Button
                      class="mt-3 rounded-full border px-4 py-2 text-[13px] transition-colors duration-200 ease-in-out hover:bg-black/5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
                      style="border-color: {hairline}; --tw-ring-color: {brand.primaryColor};"
                      onclick={useExistingEmail}
                    >
                      {formError.action}
                    </Button>
                  {/if}
                </div>
              </div>
            {/if}

            {#if mode === "signin"}
              <form onsubmit={submitSignIn} novalidate>
                <h2 class="sr-only">Sign in with your email and password</h2>

                <div class="mb-4">
                  <Label for="signin-email" class="mb-2 block text-[13px] font-medium">Email</Label>
                  <Input
                    id="signin-email"
                    type="email"
                    autocomplete="email"
                    placeholder="name@domain.com"
                    bind:value={email}
                    aria-invalid={errors.email ? "true" : "false"}
                    aria-describedby={errors.email ? "signin-email-error" : undefined}
                    class="w-full rounded-[6px] border px-4 py-3 text-[16px] transition-colors duration-200 ease-in-out focus-visible:outline-none focus-visible:ring-2 motion-reduce:transition-none"
                    style="border-color: {errors.email
                      ? brand.primaryColor
                      : hairline}; color: {brand.primaryColor}; --tw-ring-color: {brand.primaryColor};"
                  />
                  {#if errors.email}
                    <p id="signin-email-error" class="mt-2 flex items-center gap-2 text-[13px]">
                      <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
                      {errors.email}
                    </p>
                  {/if}
                </div>

                <div class="mb-6">
                  <Label for="signin-password" class="mb-2 block text-[13px] font-medium"
                    >Password</Label
                  >
                  <Input
                    id="signin-password"
                    type="password"
                    autocomplete="current-password"
                    placeholder="<your-password>"
                    bind:value={password}
                    aria-invalid={errors.password ? "true" : "false"}
                    aria-describedby={errors.password ? "signin-password-error" : undefined}
                    class="w-full rounded-[6px] border px-4 py-3 text-[16px] transition-colors duration-200 ease-in-out focus-visible:outline-none focus-visible:ring-2 motion-reduce:transition-none"
                    style="border-color: {errors.password
                      ? brand.primaryColor
                      : hairline}; color: {brand.primaryColor}; --tw-ring-color: {brand.primaryColor};"
                  />
                  {#if errors.password}
                    <p id="signin-password-error" class="mt-2 flex items-center gap-2 text-[13px]">
                      <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
                      {errors.password}
                    </p>
                  {/if}
                </div>

                <Button
                  type="submit"
                  aria-busy={status === "submitting"}
                  disabled={status === "submitting"}
                  class="flex w-full items-center justify-center gap-2 rounded-[6px] px-4 py-3 text-[14px] font-medium transition-opacity duration-200 ease-in-out hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60 motion-reduce:transition-none"
                  style="background-color: {brand.primaryColor}; color: {brand.backgroundColor}; --tw-ring-color: {brand.primaryColor};"
                >
                  {status === "submitting" ? "Signing in" : "Sign in"}
                  {#if status === "submitting"}
                    <span
                      class="h-3 w-3 rounded-full border-2 border-current border-r-transparent motion-safe:animate-spin"
                      aria-hidden="true"
                    ></span>
                  {/if}
                </Button>

                <p class="mt-4 text-center text-[13px]" style="color: {brand.neutralColor};">
                  No account yet?
                  <Button
                    class="rounded-[4px] px-1 py-1 underline underline-offset-2 transition-colors duration-200 ease-in-out hover:bg-black/5 focus-visible:outline-none focus-visible:ring-2 motion-reduce:transition-none"
                    style="color: {brand.primaryColor}; --tw-ring-color: {brand.primaryColor};"
                    onclick={() => (mode = "signup")}
                  >
                    Create one
                  </Button>
                </p>
              </form>
            {:else}
              <form onsubmit={submitSignUp} novalidate>
                <h2 class="sr-only">Create an account with an email and a password</h2>

                <div class="mb-4">
                  <Label for="signup-email" class="mb-2 block text-[13px] font-medium">Email</Label>
                  <Input
                    id="signup-email"
                    type="email"
                    autocomplete="email"
                    placeholder="name@domain.com"
                    bind:value={newEmail}
                    aria-invalid={errors.newEmail ? "true" : "false"}
                    aria-describedby={errors.newEmail ? "signup-email-error" : undefined}
                    class="w-full rounded-[6px] border px-4 py-3 text-[16px] transition-colors duration-200 ease-in-out focus-visible:outline-none focus-visible:ring-2 motion-reduce:transition-none"
                    style="border-color: {errors.newEmail
                      ? brand.primaryColor
                      : hairline}; color: {brand.primaryColor}; --tw-ring-color: {brand.primaryColor};"
                  />
                  {#if errors.newEmail}
                    <p id="signup-email-error" class="mt-2 flex items-center gap-2 text-[13px]">
                      <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
                      {errors.newEmail}
                    </p>
                  {/if}
                </div>

                <div class="mb-6">
                  <Label for="signup-password" class="mb-1 block text-[13px] font-medium"
                    >Password</Label
                  >
                  <p class="mb-2 text-[13px]" style="color: {brand.neutralColor};">
                    Stored hashed. Pick something you do not use elsewhere.
                  </p>
                  <Input
                    id="signup-password"
                    type="password"
                    autocomplete="new-password"
                    placeholder="<choose-a-password>"
                    bind:value={newPassword}
                    aria-invalid={errors.newPassword ? "true" : "false"}
                    aria-describedby={errors.newPassword ? "signup-password-error" : undefined}
                    class="w-full rounded-[6px] border px-4 py-3 text-[16px] transition-colors duration-200 ease-in-out focus-visible:outline-none focus-visible:ring-2 motion-reduce:transition-none"
                    style="border-color: {errors.newPassword
                      ? brand.primaryColor
                      : hairline}; color: {brand.primaryColor}; --tw-ring-color: {brand.primaryColor};"
                  />
                  {#if errors.newPassword}
                    <p id="signup-password-error" class="mt-2 flex items-center gap-2 text-[13px]">
                      <Icon name="AlertCircle" class="h-4 w-4 shrink-0" aria-hidden="true" />
                      {errors.newPassword}
                    </p>
                  {/if}
                </div>

                <Button
                  type="submit"
                  aria-busy={status === "submitting"}
                  disabled={status === "submitting"}
                  class="flex w-full items-center justify-center gap-2 rounded-[6px] px-4 py-3 text-[14px] font-medium transition-opacity duration-200 ease-in-out hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60 motion-reduce:transition-none"
                  style="background-color: {brand.primaryColor}; color: {brand.backgroundColor}; --tw-ring-color: {brand.primaryColor};"
                >
                  {status === "submitting" ? "Creating account" : "Create account"}
                  {#if status === "submitting"}
                    <span
                      class="h-3 w-3 rounded-full border-2 border-current border-r-transparent motion-safe:animate-spin"
                      aria-hidden="true"
                    ></span>
                  {/if}
                </Button>

                <p class="mt-4 text-center text-[13px]" style="color: {brand.neutralColor};">
                  Already registered?
                  <Button
                    class="rounded-[4px] px-1 py-1 underline underline-offset-2 transition-colors duration-200 ease-in-out hover:bg-black/5 focus-visible:outline-none focus-visible:ring-2 motion-reduce:transition-none"
                    style="color: {brand.primaryColor}; --tw-ring-color: {brand.primaryColor};"
                    onclick={() => (mode = "signin")}
                  >
                    Sign in
                  </Button>
                </p>
              </form>
            {/if}
          {/if}
        </CardContent>
      </Card>

      <p class="mt-6 text-[13px] leading-relaxed" style="color: {brand.neutralColor};">
        Signing in starts a session on this browser only. Sign out ends it, and the shelves go back
        behind this page.
      </p>
    </div>
  </main>

  <footer class="border-t" style="border-color: {hairline};">
    <div
      class="mx-auto flex w-full max-w-[1024px] flex-col gap-2 px-6 py-6 text-[13px] sm:flex-row sm:items-center sm:justify-between"
      style="color: {brand.neutralColor};"
    >
      <p>book svelte flask</p>
      <p>Free to use. One shelf list per person, kept private.</p>
    </div>
  </footer>
</div>
