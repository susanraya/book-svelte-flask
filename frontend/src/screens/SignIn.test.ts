import { render, fireEvent, screen } from "@testing-library/svelte";
import { tick } from "svelte";
import { describe, expect, it, vi, beforeEach } from "vitest";

import SignIn from "./SignIn.svelte";

const { postMock } = vi.hoisted(() => ({ postMock: vi.fn() }));

vi.mock("@/api/client", () => ({
  api: { POST: postMock },
}));

beforeEach(() => {
  postMock.mockReset();
  window.localStorage.clear();
});

async function openSignUp() {
  render(SignIn);
  await tick();
  const [createAccount] = screen.getAllByRole("button", { name: "Create account" });
  await fireEvent.click(createAccount);
  await tick();
}

async function fillAndSubmit(email: string, password: string) {
  const emailInput = document.getElementById("signup-email") as HTMLInputElement;
  const passwordInput = document.getElementById("signup-password") as HTMLInputElement;
  if (email) await fireEvent.input(emailInput, { target: { value: email } });
  if (password) await fireEvent.input(passwordInput, { target: { value: password } });
  const form = emailInput.closest("form") as HTMLFormElement;
  await fireEvent.submit(form);
  await tick();
}

async function fillAndSubmitSignIn(email: string, password: string) {
  const emailInput = document.getElementById("signin-email") as HTMLInputElement;
  const passwordInput = document.getElementById("signin-password") as HTMLInputElement;
  if (email) await fireEvent.input(emailInput, { target: { value: email } });
  if (password) await fireEvent.input(passwordInput, { target: { value: password } });
  const form = emailInput.closest("form") as HTMLFormElement;
  await fireEvent.submit(form);
  await tick();
}

describe("SignIn - sign-up form", () => {
  it("[AC-001] creates the account and signs in on a valid submission", async () => {
    postMock.mockResolvedValueOnce({
      data: {
        user_id: crypto.randomUUID(),
        email: "new.reader@example.com",
        session_token: crypto.randomUUID(),
      },
      error: undefined,
    });

    await openSignUp();
    await fillAndSubmit("new.reader@example.com", "a-strong-passphrase");
    // Allow the async submit handler to resolve.
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/auth/signup", {
      body: { email: "new.reader@example.com", password: "a-strong-passphrase" },
    });
    expect(screen.getByText("Account created")).toBeInTheDocument();
    expect(window.localStorage.getItem("session_token")).not.toBeNull();
  });

  it("[AC-002] shows the required-fields message when email or password is missing", async () => {
    await openSignUp();
    await fillAndSubmit("", "");
    await tick();

    expect(postMock).not.toHaveBeenCalled();
    expect(screen.getByText("Email and password are required")).toBeInTheDocument();
  });

  it("[AC-003] shows the already-registered message and does not create an account", async () => {
    postMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "email_already_registered", message: "That email is already registered." },
    });

    await openSignUp();
    await fillAndSubmit("susan.raya@quorq.ai", "another-passphrase");
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledTimes(1);
    expect(screen.getByText("That email is already registered")).toBeInTheDocument();
    expect(window.localStorage.getItem("session_token")).toBeNull();
  });
});

describe("SignIn - sign-in form", () => {
  it("[AC-004] signs in and stores the session token on a correct email and password", async () => {
    const sessionToken = crypto.randomUUID();
    postMock.mockResolvedValueOnce({
      data: {
        user_id: crypto.randomUUID(),
        email: "susan.raya@quorq.ai",
        session_token: sessionToken,
      },
      error: undefined,
    });

    render(SignIn);
    await tick();
    await fillAndSubmitSignIn("susan.raya@quorq.ai", "a-correct-password");
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/auth/login", {
      body: { email: "susan.raya@quorq.ai", password: "a-correct-password" },
    });
    expect(screen.getByText("Signed in")).toBeInTheDocument();
    expect(window.localStorage.getItem("session_token")).toBe(sessionToken);
  });

  it("[AC-005] shows an invalid-credentials message without revealing whether the email exists", async () => {
    postMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "invalid_credentials", message: "Invalid credentials." },
    });

    render(SignIn);
    await tick();
    await fillAndSubmitSignIn("susan.raya@quorq.ai", "a-wrong-password");
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledTimes(1);
    expect(screen.getByText("Email or password is not correct")).toBeInTheDocument();
    expect(
      screen.getByText("Check both and try again. We do not say which of the two was wrong."),
    ).toBeInTheDocument();
    expect(window.localStorage.getItem("session_token")).toBeNull();
  });
});
