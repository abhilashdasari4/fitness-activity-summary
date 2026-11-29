import React, { useState } from 'react';
import { Check, Copy, FolderTree, Terminal } from 'lucide-react';

const PROJECT_FILES = [
  { path: 'fitness_activity_summary/main.py', role: 'Launches the Tkinter desktop GUI (or CLI with --cli)' },
  { path: 'fitness_activity_summary/cli.py', role: 'Interactive 7-option terminal interface' },
  { path: 'fitness_activity_summary/requirements.txt', role: 'Matplotlib package requirement' },
  { path: 'fitness_activity_summary/README.md', role: 'Complete setup, usage, and testing guide' },
  { path: 'fitness_activity_summary/modules/validation.py', role: 'Input validation and unusual-value warnings' },
  { path: 'fitness_activity_summary/modules/storage.py', role: 'CSV + JSON save/load and corrupted file recovery' },
  { path: 'fitness_activity_summary/modules/activity.py', role: 'Add, view, delete, search, and CSV import functions' },
  { path: 'fitness_activity_summary/modules/analytics.py', role: 'Totals, averages, weekly/monthly stats, insights' },
  { path: 'fitness_activity_summary/modules/charts.py', role: '6 Matplotlib charts + PNG image saving' },
  { path: 'fitness_activity_summary/modules/reports.py', role: 'CSV, JSON, Markdown, and Plain-Text report export' },
  { path: 'fitness_activity_summary/modules/gui.py', role: '8-screen Tkinter desktop dashboard' },
  { path: 'fitness_activity_summary/data/activities.csv', role: 'Pre-loaded 35 sample records (SMP-001 to SMP-035)' },
  { path: 'fitness_activity_summary/data/activities.json', role: 'Synced JSON activity storage' },
  { path: 'fitness_activity_summary/data/sample_data.csv', role: '43-row import test dataset (38 valid + 5 invalid rows)' },
  { path: 'fitness_activity_summary/tests/test_validation.py', role: 'Unittest suite for input validation' },
  { path: 'fitness_activity_summary/tests/test_storage.py', role: 'Unittest suite for storage, recovery, search, import' },
  { path: 'fitness_activity_summary/tests/test_analytics.py', role: 'Unittest suite for analytics & report export' },
];

export function PythonGuideView() {
  const [copiedCmd, setCopiedCmd] = useState<string | null>(null);

  const copyCommand = async (id: string, cmd: string) => {
    try {
      await navigator.clipboard.writeText(cmd);
      setCopiedCmd(id);
      setTimeout(() => setCopiedCmd(null), 1800);
    } catch {
      // Clipboard may be blocked in restricted iframe contexts
    }
  };

  const commands = [
    { id: 'cd', label: '1. Open the Python project folder', cmd: 'cd fitness_activity_summary' },
    { id: 'pip', label: '2. Install Matplotlib (only external library)', cmd: 'pip install -r requirements.txt' },
    { id: 'gui', label: '3. Launch the Tkinter Desktop GUI', cmd: 'python main.py' },
    { id: 'cli', label: '4. Launch the Terminal Interface (CLI)', cmd: 'python cli.py' },
    { id: 'test', label: '5. Run all 12 Python unittest cases', cmd: 'python -m unittest discover -s tests -v' },
  ];

  return (
    <div className="space-y-5">
      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-base font-semibold text-slate-900">
          Why the Web Preview Needed a Shell & How to Run the Python Desktop App
        </h2>
        <p className="text-sm text-slate-600 mt-1.5 leading-relaxed">
          Your pure-Python project (Tkinter GUI, Matplotlib charts, CSV/JSON storage, and CLI) is saved in{' '}
          <span className="font-mono-num text-slate-900 font-semibold">fitness_activity_summary/</span>. Because
          Tkinter desktop windows cannot render inside a web browser iframe, this interactive web preview mirrors all
          8 screens so you can test the workflows directly here, while running the native Python app locally in VS Code
          on Windows 10 or Windows 11.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
          <div className="flex items-center gap-2 text-slate-900 font-semibold text-sm">
            <Terminal className="w-4 h-4 text-[#1D6FE8]" />
            Windows 10 / 11 (VS Code) Commands
          </div>
          <div className="space-y-2.5">
            {commands.map((item) => (
              <div key={item.id} className="border border-slate-200 rounded-lg p-3 bg-slate-50">
                <div className="text-xs font-medium text-slate-600 mb-1.5">{item.label}</div>
                <div className="flex items-center justify-between gap-2">
                  <code className="font-mono-num text-xs text-slate-900">{item.cmd}</code>
                  <button
                    type="button"
                    onClick={() => copyCommand(item.id, item.cmd)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-white border border-slate-200 text-xs text-slate-700 hover:bg-slate-100 whitespace-nowrap shrink-0 cursor-pointer"
                  >
                    {copiedCmd === item.id ? (
                      <>
                        <Check className="w-3 h-3 text-[#16A34A]" />
                        Copied
                      </>
                    ) : (
                      <>
                        <Copy className="w-3 h-3" />
                        Copy
                      </>
                    )}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
          <div className="flex items-center gap-2 text-slate-900 font-semibold text-sm">
            <FolderTree className="w-4 h-4 text-[#16A34A]" />
            Complete Python Project Files
          </div>
          <div className="max-h-96 overflow-y-auto divide-y divide-slate-100 border border-slate-200 rounded-lg">
            {PROJECT_FILES.map((file) => (
              <div key={file.path} className="px-3 py-2 text-xs">
                <div className="font-mono-num font-semibold text-slate-800">{file.path}</div>
                <div className="text-slate-500 mt-0.5">{file.role}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
