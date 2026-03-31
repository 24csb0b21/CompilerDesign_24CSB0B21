import { useState } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import { Terminal, AlertCircle, Code, CheckCircle, Zap, BookOpen, ArrowRight, ShieldAlert, Activity, Play } from 'lucide-react';
import './index.css'; // Ensure we use the custom CSS

function App() {
  const [sourceCode, setSourceCode] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const [language, setLanguage] = useState('cpp');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [compiling, setCompiling] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');

  const handleCompile = async () => {
    if (!sourceCode.trim()) {
      setError('Please provide source code to compile.');
      return;
    }
    setError('');
    setSuccessMessage('');
    setCompiling(true);
    setErrorMessage(''); // Clear previous error
    setResult(null);

    try {
      const response = await axios.post('http://127.0.0.1:8000/compile', {
        source_code: sourceCode,
        language: language
      });

      if (response.data.success) {
        setErrorMessage(''); // No error - compilation successful!
        setSuccessMessage('✓ Compilation successful! No errors found.');
        setError(''); // Clear any error state
      } else {
        // Populate error field with captured compiler error
        setErrorMessage(response.data.error_message);
        setSuccessMessage('');
        setError(''); // Clear any error state
      }
    } catch (err) {
      console.error(err);
      setError('Failed to connect to the compilation engine. Is the backend running?');
      setSuccessMessage('');
    } finally {
      setCompiling(false);
    }
  };

  const handleAnalyze = async () => {
    if (!sourceCode.trim() || !errorMessage.trim()) {
      setError('Please provide both source code and the error message.');
      return;
    }
    setError('');
    setLoading(true);
    setResult(null);
    console.log('[handleAnalyze] Starting analysis stream...');

    try {
      console.log('[handleAnalyze] Sending request to /analyze-stream...');
      // Use streaming endpoint for real-time response
      const response = await fetch('http://127.0.0.1:8000/analyze-stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          source_code: sourceCode,
          error_message: errorMessage,
          language: language
        })
      });

      console.log('[handleAnalyze] Response received:', response.status);
      if (!response.ok) {
        throw new Error(`Failed to analyze error: ${response.statusText}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullResponse = '';
      let chunkCount = 0;
      let currentResult = {
        simplified_explanation: '',
        why_it_happened: '',
        fix_suggestion: '',
        relevant_concept: 'Error Analysis',
        security_warnings: [],
        accuracy_score: 0.8
      };

      const extractSectionContent = (text, startMarker, endMarker) => {
        const startIndex = text.indexOf(startMarker);
        if (startIndex === -1) {
          console.log(`[extractSectionContent] "${startMarker}" not found in text (length: ${text.length})`);
          return '';
        }
        
        const contentStart = startIndex + startMarker.length;
        const endIndex = endMarker ? text.indexOf(endMarker, contentStart) : -1;
        
        let content = endIndex === -1 
          ? text.substring(contentStart) 
          : text.substring(contentStart, endIndex);
        
        content = content.trim();
        
        // For FIX section, extract and properly format the code
        if (startMarker === '[FIX]') {
          console.log('[extractSectionContent] Processing FIX section...');
          console.log('[extractSectionContent] Raw content:', repr(content.substring(0, 100)));
          
          // Remove backticks and language specifier if present
          let trimmed = content.replace(/^```[\w]*\n?/, '').replace(/\n?```$/, '').trim();
          
          // Check if code is on one line with multiple spaces (common issue)
          if (!trimmed.includes('\n') && trimmed.match(/\s{2,}(def|class|if|elif|else|for|while|return|print|try|except|with|import)/)) {
            console.log('[extractSectionContent] Detected code without newlines, fixing...');
            
            // Insert newlines before indented code blocks
            // Pattern: multiple spaces followed by a keyword
            trimmed = trimmed.replace(/(\}|\)|\:)\s{2,}(def|class|if|elif|else|for|while|except|finally|with)/g, '$1\n$2');
            trimmed = trimmed.replace(/(\))\s{2,}(print|return|pass|break|continue)/g, '$1\n    $2');
            trimmed = trimmed.replace(/(\:)\s{2,}(print|return|pass|break|continue|if|for|while|try|except)/g, '$1\n    $2');
            
            // More aggressive: any sequence of 4+ spaces followed by a letter should be a newline
            trimmed = trimmed.replace(/(\S)\s{4,}([a-zA-Z_])/g, '$1\n    $2');
            
            console.log('[extractSectionContent] After formatting:', trimmed);
          }
          
          return trimmed;
        }
        
        console.log(`[extractSectionContent] Found "${startMarker}" → "${endMarker || 'END'}": ${content.length} chars`);
        return content;
      };
      
      // Helper to show repr of string
      const repr = (str) => {
        return JSON.stringify(str).substring(0, 100);
      };

      console.log('[handleAnalyze] Starting stream read...');
      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          console.log('[handleAnalyze] Stream complete');
          console.log('[handleAnalyze] Final fullResponse length:', fullResponse.length);
          console.log('[handleAnalyze] Full response includes [EXPLANATION]:', fullResponse.includes('[EXPLANATION]'));
          console.log('[handleAnalyze] Full response includes [WHY]:', fullResponse.includes('[WHY]'));
          console.log('[handleAnalyze] Full response includes [FIX]:', fullResponse.includes('[FIX]'));
          console.log('[handleAnalyze] ===== FULL RESPONSE START =====');
          console.log(fullResponse);
          console.log('[handleAnalyze] ===== FULL RESPONSE END =====');
          
          // Final extraction after stream is complete
          const explanation = extractSectionContent(fullResponse, '[EXPLANATION]', '[WHY]');
          const why = extractSectionContent(fullResponse, '[WHY]', '[FIX]');
          const fix = extractSectionContent(fullResponse, '[FIX]', '');
          
          // Final update with complete response
          setResult({
            simplified_explanation: explanation || 'Unable to extract explanation',
            why_it_happened: why || 'Unable to extract reason',
            fix_suggestion: fix || 'Unable to extract fix',
            relevant_concept: 'Error Analysis',
            security_warnings: [],
            accuracy_score: 0.8
          });
          
          break;
        }

        const chunk = decoder.decode(value);
        chunkCount++;
        console.log(`[handleAnalyze] Chunk ${chunkCount}: ${chunk.length} bytes`);
        
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6); // Remove 'data: ' prefix
            fullResponse += data;
            
            // Extract each section progressively
            const explanation = extractSectionContent(fullResponse, '[EXPLANATION]', '[WHY]');
            const why = extractSectionContent(fullResponse, '[WHY]', '[FIX]');
            const fix = extractSectionContent(fullResponse, '[FIX]', '');
            
            // Only update if something meaningful changed
            if (explanation || why || fix) {
              setResult({
                simplified_explanation: explanation || 'Analyzing...',
                why_it_happened: why || 'Processing...',
                fix_suggestion: fix || 'Generating fix...',
                relevant_concept: 'Error Analysis',
                security_warnings: [],
                accuracy_score: 0.8
              });
            }
          }
        }
      }
    } catch (err) {
      console.error(err);
      setError('Failed to connect to the analysis engine. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0f172a] text-white font-sans selection:bg-purple-500 selection:text-white overflow-x-hidden">

      {/* Header */}
      <header className="border-b border-gray-800 bg-[#0f172a]/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="bg-gradient-to-br from-purple-500 to-blue-600 p-2 rounded-lg">
              <Terminal size={20} className="text-white" />
            </div>
            <h1 className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-blue-400">
              Compiler<span className="text-white">Whisperer</span>
            </h1>
          </div>
          <div className="text-sm text-gray-400 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
            System Online
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12 grid lg:grid-cols-2 gap-12">

        {/* Left Column: Input */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5 }}
          className="space-y-8"
        >
          <div>
            <h2 className="text-3xl font-bold mb-4">Decode the cryptic.</h2>
            <p className="text-gray-400 text-lg leading-relaxed">
              Paste your code, compile it to capture errors, and let AI explain them in plain English.
            </p>
          </div>

          {/* Code Input */}
          <div className="space-y-4">
            <div className="flex items-center justify-between mb-2">
              <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
                <Code size={16} className="text-blue-400" /> Source Code
              </label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="bg-[#1e293b] text-sm text-gray-300 border border-gray-700 rounded-lg px-3 py-1 focus:outline-none focus:border-blue-500 transition-colors cursor-pointer"
              >
                <option value="cpp">C++</option>
                <option value="c">C</option>
                <option value="python">Python</option>
              </select>
            </div>
            <div className="relative group">
              <div className="absolute -inset-0.5 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl opacity-20 group-hover:opacity-40 transition duration-300 blur"></div>
              <textarea
                value={sourceCode}
                onChange={(e) => setSourceCode(e.target.value)}
                placeholder="// Paste your C++ or Python code here..."
                className="relative w-full h-48 bg-[#1e293b] border border-gray-700 rounded-xl p-4 font-mono text-sm text-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-500/50 resize-none placeholder:text-gray-600 shadow-xl"
              />
            </div>
          </div>

          {/* Error Input */}
          <div className="space-y-4">
            <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
              <AlertCircle size={16} className="text-red-400" /> Compiler Error
            </label>
            <div className="relative group">
              <div className="absolute -inset-0.5 bg-gradient-to-r from-red-500 to-orange-600 rounded-xl opacity-20 group-hover:opacity-40 transition duration-300 blur"></div>
              <textarea
                value={errorMessage}
                onChange={(e) => setErrorMessage(e.target.value)}
                placeholder="Ex: error: 'x' was not declared in this scope..."
                className="relative w-full h-32 bg-[#1e293b] border border-gray-700 rounded-xl p-4 font-mono text-sm text-red-300 focus:outline-none focus:ring-2 focus:ring-red-500/50 resize-none placeholder:text-gray-600 shadow-xl"
              />
            </div>
          </div>

          {/* Action Buttons */}
          {error && <p className="text-red-400 text-sm animate-pulse">{error}</p>}
          {successMessage && <p className="text-green-400 text-sm animate-pulse">{successMessage}</p>}

          <div className="flex gap-3">
            <button
              onClick={handleCompile}
              disabled={compiling || loading}
              className="group relative flex-1 flex items-center justify-center gap-2 bg-blue-600 text-white font-bold py-4 rounded-xl hover:bg-blue-700 transition-all active:scale-[0.98] disabled:opacity-70 disabled:cursor-not-allowed overflow-hidden shadow-[0_0_20px_rgba(59,130,246,0.3)]"
            >
              {compiling ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Compiling...
                </span>
              ) : (
                <>
                  <Play size={18} className="group-hover:text-cyan-300 transition-colors" />
                  <span>Compile & Capture Error</span>
                </>
              )}
            </button>

            <button
              onClick={handleAnalyze}
              disabled={loading || compiling}
              className="group relative flex-1 flex items-center justify-center gap-2 bg-white text-black font-bold py-4 rounded-xl hover:bg-gray-100 transition-all active:scale-[0.98] disabled:opacity-70 disabled:cursor-not-allowed overflow-hidden shadow-[0_0_20px_rgba(255,255,255,0.3)]"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-5 w-5 text-black" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Analyzing...
                </span>
              ) : (
                <>
                  <Zap size={20} className="group-hover:text-amber-500 transition-colors" />
                  <span>Explain This Error</span>
                  <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
                </>
              )}
            </button>
          </div>
        </motion.div>

        {/* Right Column: Results */}
        <div className="relative">
          <AnimatePresence mode="wait">
            {!result && !loading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="h-full flex flex-col items-center justify-center text-center opacity-50 border-2 border-dashed border-gray-800 rounded-2xl p-8"
              >
                <div className="w-16 h-16 bg-gray-800 rounded-full flex items-center justify-center mb-4">
                  <BookOpen className="text-gray-500" />
                </div>
                <h3 className="text-xl font-medium text-gray-400">Ready to Assist</h3>
                <p className="text-gray-600 mt-2 max-w-sm">
                  Your personal AI tutor is standing by. Feed it some bugs to squash.
                </p>
              </motion.div>
            )}

            {result && (
              <motion.div
                key="result"
                initial={{ opacity: 0, y: 20, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9 }}
                transition={{ type: "spring", stiffness: 200, damping: 20 }}
                className="space-y-6"
              >
                {/* Result Cards */}
                <div className="bg-[#1e293b]/50 backdrop-blur-xl border border-gray-700 rounded-2xl p-1 overflow-hidden shadow-2xl">
                  {/* Simplified Explanation */}
                  <div className="p-6 border-b border-gray-700/50">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="bg-blue-500/10 p-2 rounded-lg">
                        <BookOpen size={20} className="text-blue-400" />
                      </div>
                      <h3 className="text-lg font-semibold text-blue-100">What It Means</h3>
                    </div>
                    <p className="text-gray-300 leading-relaxed text-lg whitespace-pre-wrap">
                      {result.simplified_explanation}
                    </p>
                  </div>

                  {/* Why It Happened */}
                  <div className="p-6 border-b border-gray-700/50">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="bg-orange-500/10 p-2 rounded-lg">
                        <AlertCircle size={20} className="text-orange-400" />
                      </div>
                      <h3 className="text-lg font-semibold text-orange-100">Why It Happened</h3>
                    </div>
                    <p className="text-gray-300 leading-relaxed text-lg whitespace-pre-wrap">
                      {result.why_it_happened}
                    </p>
                  </div>

                  {/* Fix Suggestion */}
                  <div className="p-6 bg-gradient-to-b from-transparent to-green-500/5">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="bg-green-500/10 p-2 rounded-lg">
                        <CheckCircle size={20} className="text-green-400" />
                      </div>
                      <h3 className="text-lg font-semibold text-green-100">Suggested Fix</h3>
                    </div>
                    <pre className="bg-[#0f172a] rounded-lg p-4 border-l-4 border-green-500 font-mono text-sm text-green-300 overflow-x-auto whitespace-pre-wrap break-words">
                      {result.fix_suggestion}
                    </pre>
                  </div>
                </div>

                {/* Concept Card */}
                {result.relevant_concept && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.2 }}
                    className="bg-purple-900/20 border border-purple-500/20 rounded-xl p-4 flex items-center justify-between"
                  >
                    <div className="flex items-center gap-3">
                      <Zap size={18} className="text-purple-400" />
                      <span className="text-purple-200 text-sm font-medium">Core Concept:</span>
                    </div>
                    <span className="bg-purple-500/20 text-purple-300 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
                      {result.relevant_concept}
                    </span>
                  </motion.div>
                )}

                {/* AI Confidence / Accuracy Score */}
                {result.accuracy_score !== undefined && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.3 }}
                    className="bg-blue-900/20 border border-blue-500/20 rounded-xl p-4 flex items-center justify-between"
                  >
                    <div className="flex items-center gap-3">
                      <Activity size={18} className="text-blue-400" />
                      <span className="text-blue-200 text-sm font-medium">AI Confidence Score:</span>
                    </div>
                    <span className="bg-blue-500/20 text-blue-300 px-3 py-1 rounded-full text-xs font-bold font-mono">
                      {(result.accuracy_score * 100).toFixed(1)}%
                    </span>
                  </motion.div>
                )}

                {/* Security Warnings */}
                {result.security_warnings && result.security_warnings.length > 0 && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.4 }}
                    className="bg-red-900/20 border border-red-500/50 rounded-xl p-4 flex flex-col gap-3"
                  >
                    <div className="flex items-center gap-3">
                      <ShieldAlert size={18} className="text-red-400" />
                      <span className="text-red-200 text-sm font-bold uppercase tracking-wider">Security Warning</span>
                    </div>
                    <ul className="list-disc list-inside text-sm text-red-300 space-y-1">
                      {result.security_warnings.map((warning, idx) => (
                        <li key={idx}>{warning}</li>
                      ))}
                    </ul>
                  </motion.div>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}

export default App;
