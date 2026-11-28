import summaryJson from "../../data/testSummary.json";
import { CardSection, Scroller } from "../ui/Primitives";

interface Row { group: string; tool: string; tests: number; passed: number; detail: string; rerun: string }
export interface TestSummary {
  commit: string; generated: string; total_distinct: number; failed: number;
  rows: Row[]; real_data: [string, string][]; defects: string[]; not_tested: string[];
}

const REPORT = "https://github.com/SlothDevs-SIH/GEOAI_04_SLOTHDEV/blob/main/docs/TEST_REPORT.md";
const n = (v: number) => v.toLocaleString("en-IN");

/**
 * "How we tested it": the numbers come from the raw test runs (scripts/build_test_summary.py writes this file), never typed by hand.
 * The same run files produce docs/TEST_REPORT.md. What was not tested is listed beside what was.
 */
export default function TestingCard({ summary = summaryJson as TestSummary }: { summary?: TestSummary }) {
  const s = summary;
  return (
    <CardSection title="How we tested it" testid="testing">
      <p data-testid="testing-total" className="m-0 text-h2 text-fg">
        {n(s.total_distinct)} automated tests and checks, {s.failed === 0 ? "none failing" : `${n(s.failed)} failing`}
      </p>
      <p className="mt-s4 text-small text-muted">Run on commit {s.commit} ({s.generated}). Counts come from the saved test runs, not from memory.</p>
      <Scroller testid="testing-scroller">
        <table className="mt-s12 w-full min-w-[520px] border-separate border-spacing-0 text-small">
          <thead>
            <tr className="text-left text-tiny text-muted">
              <th scope="col" className="px-s8 pb-s8 font-medium">What was tested</th>
              <th scope="col" className="w-20 px-s8 pb-s8 text-right font-medium">Tests</th>
              <th scope="col" className="w-20 px-s8 pb-s8 text-right font-medium">Passed</th>
            </tr>
          </thead>
          <tbody>
            {s.rows.map((r) => (
              <tr key={r.group} className="align-top">
                <th scope="row" className="border-t border-line px-s8 py-s8 text-left font-normal text-fg">
                  <b className="font-semibold">{r.group}</b>
                  <span className="mt-0.5 block text-tiny text-secondary">{r.detail}</span>
                </th>
                <td className="border-t border-line px-s8 py-s8 text-right tabular-nums text-fg">{n(r.tests)}</td>
                <td className="border-t border-line px-s8 py-s8 text-right tabular-nums text-fg">{n(r.passed)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Scroller>
      <p className="mt-s8 text-tiny text-muted">
        The black-box API suite was also run on the Docker image and on the live site; those runs repeat the same checks on another target, so they are not added to the total.
      </p>

      <h3 className="mb-s4 mt-s18 text-small font-semibold text-fg">Checks on real data</h3>
      <ul data-testid="testing-real-data" className="m-0 flex list-disc flex-col gap-s4 pl-s18 text-small text-secondary">
        {s.real_data.map(([what, size]) => <li key={what}>{what}: <b className="font-semibold text-fg">{size}</b></li>)}
      </ul>

      <details className="mt-s12" data-testid="testing-defects">
        <summary className="tap cursor-pointer text-small font-semibold text-fg">{s.defects.length} defects the tests found, all fixed</summary>
        <ol className="mb-0 mt-s8 flex list-decimal flex-col gap-s4 pl-s18 text-small text-secondary">
          {s.defects.map((d) => <li key={d}>{d}</li>)}
        </ol>
      </details>
      <details className="mt-s8" data-testid="testing-not-tested">
        <summary className="tap cursor-pointer text-small font-semibold text-fg">What we did not test</summary>
        <ul className="mb-0 mt-s8 flex list-disc flex-col gap-s4 pl-s18 text-small text-secondary">
          {s.not_tested.map((d) => <li key={d}>{d}</li>)}
        </ul>
      </details>
      <p className="mt-s12 text-small"><a className="tap text-accent" href={REPORT} target="_blank" rel="noreferrer">Full test report with how to rerun every suite ↗</a></p>
    </CardSection>
  );
}
