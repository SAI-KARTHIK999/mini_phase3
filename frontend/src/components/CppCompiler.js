import React, { useState, useEffect } from 'react';
import Editor from '@monaco-editor/react';
import './CppCompiler.css';

/**
 * C++ Compiler Component - Executive Dark Mode Theme (Monaco Editor)
 *
 * Props:
 *  - initialDifficulty: 'Easy' | 'Medium' | 'Hard'
 *  - initialQuestion: {
 *      title, description, example, template, testCases: [{ input, expected }]
 *    }
 *
 * Features:
 *  - Monaco-based C++ editor with syntax highlighting
 *  - Test case execution
 *  - Custom input/output console
 *  - Real-time code execution via backend API
 */

const CPP_TEMPLATE = (title) => `// ${title || 'Solve the problem'}
// Implement your solution in modern C++ (g++ -std=c++17)

#include <bits/stdc++.h>
using namespace std;

int main() {
    // TODO: Implement your solution here
    return 0;
}
`;

const EXECUTIVE_DARK_THEME = {
  base: 'vs-dark',
  inherit: true,
  rules: [
    { token: 'keyword', foreground: 'D4AF37', fontStyle: 'bold' },
    { token: 'type', foreground: 'B8BFC7' },
    { token: 'string', foreground: 'A5D6FF' },
    { token: 'number', foreground: 'F59E0B' },
    { token: 'comment', foreground: '6B7280', fontStyle: 'italic' },
  ],
  colors: {
    'editor.background': '#0F0F0F',
    'editor.foreground': '#F5F5F5',
    'editorLineNumber.foreground': '#4B5563',
    'editorLineNumber.activeForeground': '#D4AF37',
    'editorCursor.foreground': '#D4AF37',
    'editor.selectionBackground': '#312E81',
    'editor.inactiveSelectionBackground': '#1F2933',
    'editor.lineHighlightBackground': '#111827',
    'editorBracketMatch.border': '#D4AF37',
  },
};

const editorOptions = {
  fontFamily: "'Consolas', 'Monaco', 'Courier New', monospace",
  fontSize: 14,
  minimap: { enabled: false },
  scrollBeyondLastLine: false,
  automaticLayout: true,
  smoothScrolling: true,
  renderWhitespace: 'selection',
  bracketPairColorization: { enabled: true },
  padding: { top: 16, bottom: 16 },
};

function CppCompiler({ initialDifficulty = 'Easy', initialQuestion = null }) {
  const [code, setCode] = useState('');
  const [activeTab, setActiveTab] = useState('tests'); // 'tests' | 'console'
  const [customInput, setCustomInput] = useState('');
  const [testResults, setTestResults] = useState(null);
  const [consoleOutput, setConsoleOutput] = useState('');
  const [isRunning, setIsRunning] = useState(false);

  const EXECUTE_API_URL = 'http://localhost:5001/api/execute-code';

  // Initialize editor with C++ template
  useEffect(() => {
    const title = initialQuestion?.title || 'Practice DSA Problem';
    const template = CPP_TEMPLATE(title);
    setCode(template);
  }, [initialQuestion]);

  const handleEditorChange = (value) => {
    setCode(value ?? '');
  };

  const handleEditorDidMount = (editor, monaco) => {
    try {
      monaco.editor.defineTheme('executive-dark', EXECUTIVE_DARK_THEME);
      monaco.editor.setTheme('executive-dark');
    } catch (e) {
      // Fallback to default theme if theme registration fails
      monaco.editor.setTheme('vs-dark');
    }
  };

  const handleResetCode = () => {
    const title = initialQuestion?.title || 'Practice DSA Problem';
    const template = CPP_TEMPLATE(title);
    setCode(template);
    setTestResults(null);
    setConsoleOutput('');
  };

  const handleRunAllTests = async () => {
    if (!initialQuestion?.testCases || initialQuestion.testCases.length === 0) {
      setTestResults({
        summary: 'No predefined test cases for this question.',
        allPassed: false,
        items: [],
      });
      setActiveTab('tests');
      return;
    }

    setIsRunning(true);
    setConsoleOutput('');
    setTestResults(null);

    try {
      const response = await fetch(EXECUTE_API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          language: 'cpp',
          code,
          mode: 'tests',
          testCases: initialQuestion.testCases || [],
        }),
      });

      const data = await response.json().catch(() => null);

      if (!response.ok || !data) {
        setTestResults({
          summary: data?.error || `Failed to run tests (status ${response.status})`,
          allPassed: false,
          items: [],
        });
      } else {
        setTestResults({
          summary: data.summary,
          allPassed: data.allPassed,
          items: data.items || [],
        });
      }

      setActiveTab('tests');
    } catch (err) {
      setTestResults({
        summary: `Error while running tests: ${String(err)}`,
        allPassed: false,
        items: [],
      });
      setActiveTab('tests');
    } finally {
      setIsRunning(false);
    }
  };

  const handleRunWithCustomInput = async () => {
    setIsRunning(true);
    setConsoleOutput('Running...');

    try {
      const response = await fetch(EXECUTE_API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          language: 'cpp',
          code,
          mode: 'input',
          customInput,
        }),
      });

      const data = await response.json().catch(() => null);

      if (!response.ok || !data) {
        setConsoleOutput(data?.error || `Server error while executing code (status ${response.status}).`);
      } else if (data.ok) {
        const base = (data.output || '').trim();
        const stderr = (data.stderr || '').trim();
        const stderrPart = stderr ? `\n\nstderr:\n${stderr}` : '';
        setConsoleOutput(base || '[no output]' + stderrPart);
      } else {
        const base = (data.output || '').trim();
        const stderr = (data.stderr || '').trim();
        const errorMsg = data.error || 'Execution failed.';
        const stderrPart = stderr ? `\n\nstderr:\n${stderr}` : '';
        setConsoleOutput(`Error: ${errorMsg}\n\nstdout:\n${base}${stderrPart}`);
      }
    } catch (err) {
      setConsoleOutput(`Error reaching compiler service: ${String(err)}`);
    } finally {
      setIsRunning(false);
      setActiveTab('console');
    }
  };

  const difficultyClass = (initialDifficulty || '').toLowerCase();

  return (
    <div className="cpp-compiler">
      <div className="compiler-layout">
        {/* Left: Question Panel */}
        <div className="question-panel">
          <div className="question-header">
            <div className="question-title-section">
              <h3>{initialQuestion?.title || 'Practice DSA Problem'}</h3>
              {initialDifficulty && (
                <span className={`difficulty-badge ${difficultyClass}`}>
                  {initialDifficulty}
                </span>
              )}
            </div>
            {initialQuestion?.description && (
              <p className="question-description">{initialQuestion.description}</p>
            )}
          </div>

          <div className="question-content">
            {initialQuestion?.example && (
              <div className="examples-section">
                <h4>Example</h4>
                <div className="example-card">
                  <pre>{initialQuestion.example}</pre>
                </div>
              </div>
            )}

            {initialQuestion?.testCases && initialQuestion.testCases.length > 0 && (
              <div className="test-cases-preview">
                <h4>Test Cases</h4>
                <div className="test-cases-list">
                  {initialQuestion.testCases.slice(0, 3).map((tc, idx) => (
                    <div key={idx} className="test-case-preview">
                      <div className="test-case-row">
                        <span className="test-case-label">Input:</span>
                        <code>{tc.input}</code>
                      </div>
                      <div className="test-case-row">
                        <span className="test-case-label">Expected:</span>
                        <code className="expected">{tc.expected}</code>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Right: Compiler Workspace */}
        <div className="compiler-workspace">
          <div className="code-section">
            <div className="editor-toolbar">
              <div className="toolbar-left">
                <div className="language-badge">
                  <span className="language-icon">⚙️</span>
                  <span>C++</span>
                </div>
              </div>
              <div className="toolbar-actions">
                <button
                  className="btn btn-ghost"
                  type="button"
                  onClick={handleResetCode}
                  disabled={isRunning}
                >
                  Reset
                </button>
                <button
                  className="btn btn-secondary"
                  type="button"
                  onClick={handleRunWithCustomInput}
                  disabled={isRunning}
                >
                  Run
                </button>
                <button
                  className="btn btn-primary"
                  type="button"
                  onClick={handleRunAllTests}
                  disabled={isRunning}
                >
                  {isRunning ? (
                    <>
                      <span className="spinner"></span>
                      Running...
                    </>
                  ) : (
                    'Run Tests'
                  )}
                </button>
              </div>
            </div>

            <div className="editor-container">
              <div className="cpp-monaco-editor">
                <Editor
                  height="100%"
                  defaultLanguage="cpp"
                  language="cpp"
                  theme="executive-dark"
                  value={code}
                  onChange={handleEditorChange}
                  options={editorOptions}
                  onMount={handleEditorDidMount}
                />
              </div>
            </div>
          </div>

          <div className="output-section">
            <div className="output-tabs">
              <button
                type="button"
                className={`output-tab ${activeTab === 'tests' ? 'active' : ''}`}
                onClick={() => setActiveTab('tests')}
              >
                <span>Test Results</span>
                {testResults && (
                  <span className={`tab-badge ${testResults.allPassed ? 'success' : 'error'}`}>
                    {testResults.items.filter((r) => r.passed).length}/{testResults.items.length}
                  </span>
                )}
              </button>
              <button
                type="button"
                className={`output-tab ${activeTab === 'console' ? 'active' : ''}`}
                onClick={() => setActiveTab('console')}
              >
                Console
              </button>
            </div>

            <div className="output-content">
              {activeTab === 'tests' ? (
                <div className="test-results-container">
                  {testResults ? (
                    <>
                      <div className={`test-summary ${testResults.allPassed ? 'all-passed' : 'some-failed'}`}>
                        <div className="summary-content">
                          <span className="summary-icon">
                            {testResults.allPassed ? '✓' : '✗'}
                          </span>
                          <span className="summary-text">{testResults.summary}</span>
                        </div>
                      </div>
                      <div className="test-results-list">
                        {testResults.items.map((r) => (
                          <div
                            key={r.index}
                            className={`test-result-item ${r.passed ? 'passed' : 'failed'}`}
                          >
                            <div className="test-result-header">
                              <span className="test-status-icon">
                                {r.passed ? '✓' : '✗'}
                              </span>
                              <span className="test-case-number">Test Case {r.index}</span>
                              <span className={`test-status-badge ${r.passed ? 'pass' : 'fail'}`}>
                                {r.passed ? 'Passed' : 'Failed'}
                              </span>
                            </div>
                            <div className="test-result-details">
                              <div className="test-detail-row">
                                <span className="test-label">Input:</span>
                                <code className="test-value">{r.input}</code>
                              </div>
                              <div className="test-detail-row">
                                <span className="test-label">Expected:</span>
                                <code className="test-value expected">{r.expected}</code>
                              </div>
                              <div className="test-detail-row">
                                <span className="test-label">Output:</span>
                                <code className={`test-value ${r.passed ? '' : 'mismatch'}`}>
                                  {r.actual === null || r.actual === undefined ? 'N/A' : r.actual}
                                </code>
                              </div>
                              {r.error && (
                                <div className="test-detail-row error">
                                  <span className="test-label">Error:</span>
                                  <code className="test-value error-text">{r.error}</code>
                                </div>
                              )}
                              {r.stderr && r.stderr.trim() && (
                                <div className="test-detail-row error">
                                  <span className="test-label">Stderr:</span>
                                  <code className="test-value error-text">{r.stderr}</code>
                                </div>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    </>
                  ) : (
                    <div className="output-placeholder">
                      <p>Click "Run Tests" to execute your solution against all test cases.</p>
                    </div>
                  )}
                </div>
              ) : (
                <div className="console-container">
                  <div className="console-input-section">
                    <label htmlFor="custom-input">Custom Input</label>
                    <textarea
                      id="custom-input"
                      className="console-input"
                      value={customInput}
                      onChange={(e) => setCustomInput(e.target.value)}
                      placeholder="Enter custom input here..."
                      disabled={isRunning}
                    />
                  </div>
                  <div className="console-output-section">
                    <label>Output</label>
                    <div className="console-output-display">
                      {consoleOutput || (
                        <span className="console-placeholder">
                          Output will appear here after running your code.
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default CppCompiler;

