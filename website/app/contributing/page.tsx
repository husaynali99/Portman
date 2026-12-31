import type { Metadata } from "next";
import { CodeBlock } from "@/components/CodeBlock";

export const metadata: Metadata = {
  title: "Contributing",
  description: "How to set up Portman locally, run tests, and submit pull requests.",
};

export default function ContributingPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-14 sm:px-6 space-y-10">
      <div className="space-y-3">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white sm:text-4xl">
          Contributing
        </h1>
        <p className="text-slate-600 dark:text-slate-300">
          Contributions are welcome. Portman uses strict typing, Ruff linting, and automated unit, security, and integration tests.
        </p>
      </div>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
          Development Setup &amp; Test Suite
        </h2>
        <CodeBlock
          language="bash"
          title="Run checks & tests"
          code={"pip install -e .[dev]\nruff check src tests\nmypy src\npytest --cov=portman"}
        />
      </section>

      <section className="space-y-3 text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
          Architecture &amp; Standards
        </h2>
        <p>
          Core logic lives in <code>src/portman/core/</code> and must remain free of CLI prompts or Rich console output. OS-specific rules belong in <code>src/portman/platforms/</code>.
        </p>
        <p>
          Pull requests must pass Ruff, mypy (<code>strict = true</code>), and pytest without disabling safety checks or mocking away real socket integration coverage.
        </p>
      </section>
    </div>
  );
}
