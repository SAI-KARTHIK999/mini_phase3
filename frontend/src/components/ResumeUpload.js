import React, { useState } from 'react';
import './ResumeUpload.css';

function ResumeUpload({ onResumeUploaded, userId, consentId }) {
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState(null);
  const [resumeData, setResumeData] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      // Validate file type
      if (selectedFile.type !== 'application/pdf') {
        setError('Please upload a PDF file only.');
        setFile(null);
        return;
      }
      
      // Validate file size (max 10MB)
      if (selectedFile.size > 10 * 1024 * 1024) {
        setError('File size must be less than 10MB.');
        setFile(null);
        return;
      }
      
      setError(null);
      setFile(selectedFile);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a PDF file to upload.');
      return;
    }

    setIsUploading(true);
    setError(null);
    setUploadProgress(0);

    const formData = new FormData();
    formData.append('resume', file);
    formData.append('user_id', userId || '');
    formData.append('consent_id', consentId || '');

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 200);

      const response = await fetch('http://localhost:5001/api/resume/upload', {
        method: 'POST',
        body: formData
      });

      clearInterval(progressInterval);
      setUploadProgress(100);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Upload failed' }));
        throw new Error(errorData.error || `Server error: ${response.status}`);
      }

      const data = await response.json();
      setResumeData(data);
      
      // Call the callback with parsed resume data
      if (onResumeUploaded) {
        onResumeUploaded(data);
      }
    } catch (err) {
      console.error('Resume upload error:', err);
      setError(err.message || 'Failed to upload resume. Please try again.');
      setUploadProgress(0);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="resume-upload-container">
      <div className="resume-upload-card">
        <div className="resume-upload-header">
          <div className="upload-icon">📄</div>
          <h2>Upload Your Resume</h2>
          <p className="upload-description">
            Upload your resume in PDF format so we can generate personalized interview questions based on your experience and skills.
          </p>
        </div>

        {!resumeData ? (
          <>
            <div className="file-upload-section">
              <div className="file-input-wrapper">
                <input
                  type="file"
                  id="resume-file"
                  accept=".pdf,application/pdf"
                  onChange={handleFileChange}
                  disabled={isUploading}
                  className="file-input"
                />
                <label htmlFor="resume-file" className="file-input-label">
                  {file ? file.name : 'Choose PDF File'}
                </label>
              </div>
              
              {file && (
                <div className="file-info">
                  <span className="file-name">✓ {file.name}</span>
                  <span className="file-size">({(file.size / 1024).toFixed(2)} KB)</span>
                </div>
              )}
            </div>

            {error && (
              <div className="error-message">
                <span className="error-icon">⚠️</span>
                <span>{error}</span>
              </div>
            )}

            {isUploading && (
              <div className="upload-progress-container">
                <div className="upload-status">
                  {uploadProgress < 100 ? '📤 Uploading and analyzing resume...' : '✅ Analysis complete!'}
                </div>
                <div className="progress-bar-container">
                  <div className="progress-bar-fill" style={{ width: `${uploadProgress}%` }}></div>
                </div>
                <div className="progress-text">{uploadProgress}%</div>
              </div>
            )}

            <div className="upload-actions">
              <button
                className="button button-primary"
                onClick={handleUpload}
                disabled={!file || isUploading}
              >
                {isUploading ? 'Processing...' : 'Upload & Analyze Resume'}
              </button>
            </div>

            <div className="upload-guidelines">
              <h4>Guidelines:</h4>
              <ul>
                <li>Upload a PDF file (max 10MB)</li>
                <li>Ensure your resume includes your skills, experience, and education</li>
                <li>The system will analyze your resume to generate relevant interview questions</li>
              </ul>
            </div>
          </>
        ) : (
          <div className="resume-analysis-result">
            <div className="success-message">
              <span className="success-icon">✅</span>
              <h3>Resume Successfully Analyzed!</h3>
            </div>
            
            <div className="resume-summary">
              <h4>Resume Summary:</h4>
              {resumeData.summary && (
                <div className="summary-section">
                  <p><strong>Skills Found:</strong> {resumeData.summary.skills?.join(', ') || 'N/A'}</p>
                  <p><strong>Experience:</strong> {resumeData.summary.experience || 'N/A'}</p>
                  <p><strong>Education:</strong> {resumeData.summary.education || 'N/A'}</p>
                </div>
              )}
            </div>

            <div className="resume-actions">
              <button
                className="button button-secondary"
                onClick={() => {
                  setFile(null);
                  setResumeData(null);
                  setError(null);
                  setUploadProgress(0);
                }}
              >
                Upload Different Resume
              </button>
              <button
                className="button button-primary"
                onClick={() => onResumeUploaded && onResumeUploaded(resumeData)}
              >
                Continue to Interview
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default ResumeUpload;

