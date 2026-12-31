import type { Metadata } from "next";
import { CodeBlock } from "@/components/CodeBlock";

export const metadata: Metadata = {
  title: "Installation",
  description: "Install Portman on Windows, Linux, and macOS using pip, pipx, uv, or from source.",
};

export default function InstallationPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-14 sm:px-6 space-y-10">
      <div className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white sm:text-4xl">
          Installation
        </h1>
        <p className="text-lg text-slate-600 dark:text-slate-300">
          Portman requires Python 3.10 or newer and works on Windows 10/11, Linux, and macOS.
        </p>
      </div>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
          Install via pip, pipx, or uv
        </h2>
        <CodeBlock
          language="bash"
          title="pip"
          code="pip install portman"
        />
        <CodeBlock
          language="bash"
          title="pipx (isolated CLI environment)"
          code="pipx install portman"
        />
        <CodeBlock
          language="bash"
          title="uv tool"
          code="uv tool install portman"
        />
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
          Install from Source (Windows PowerShell)
        </h2>
        <CodeBlock
          language="powershell"
          title="PowerShell"
          code={
            "git clone https://github.com/portman-cli/portman.git\n" +
            "cd portman\n" +
            "python -m venv .venv\n" +
            ".\\.venv\\Scripts\\Activate.ps1\n" +
            "pip install -e .[dev]"
          }
        />
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
          Install from Source (Linux / macOS)
        </h2>
        <CodeBlock
          language="bash"
          title="bash / zsh"
          code={
            "git clone https://github.com/portman-cli/portman.git\n" +
            "cd portman\n" +
            "python3 -m venv .venv\n" +
            "source .venv/bin/activate\n" +
            "pip install -e '.[dev]'"
          }
        />
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
          Verify Installation
        </h2>
        <CodeBlock
          language="bash"
          title="Verification"
          code={"portman version\nportman doctor\nportman ls"}
        />
      </section>
    </div>
  );
}
