'use client';

import { useState } from 'react';
import { Upload, FileText, Clock, CheckCircle, AlertCircle } from 'lucide-react';

export default function DashboardPage() {
  const [isDragging, setIsDragging] = useState(false);

  // Mock recent documents
  const recentDocuments = [
    { id: '1', title: 'Contract_2025.pdf', status: 'signed', date: '2025-12-10' },
    { id: '2', title: 'NDA_Draft.pdf', status: 'pending', date: '2025-12-09' },
    { id: '3', title: 'Invoice_123.pdf', status: 'draft', date: '2025-12-08' },
  ];

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'signed':
        return <CheckCircle className="w-4 h-4 text-success-500" />;
      case 'pending':
        return <Clock className="w-4 h-4 text-warning-500" />;
      default:
        return <FileText className="w-4 h-4 text-gray-400" />;
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'signed':
        return <span className="text-success-600">Signed</span>;
      case 'pending':
        return <span className="text-warning-600">Pending</span>;
      default:
        return <span className="text-gray-500">Draft</span>;
    }
  };

  return (
    <div className="max-w-5xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Dashboard</h1>

      {/* Upload Zone */}
      <div className="card mb-8">
        <div
          className={`upload-zone ${isDragging ? 'dragover' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={(e) => { e.preventDefault(); setIsDragging(false); }}
          onDrop={(e) => { e.preventDefault(); setIsDragging(false); }}
        >
          <Upload className="w-10 h-10 text-gray-400 mb-3" />
          <h3 className="text-base font-medium text-gray-900 mb-1">
            Drag & drop your PDF here
          </h3>
          <p className="text-sm text-gray-500 mb-3">
            PDF files up to 30MB
          </p>
          <label className="btn-primary cursor-pointer">
            <input type="file" accept=".pdf" className="hidden" />
            Choose File
          </label>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Documents this month</p>
              <p className="text-2xl font-bold text-gray-900">1 / 3</p>
            </div>
            <div className="w-10 h-10 bg-solar-100 rounded-lg flex items-center justify-center">
              <FileText className="w-5 h-5 text-solar-600" />
            </div>
          </div>
        </div>
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Pending signatures</p>
              <p className="text-2xl font-bold text-gray-900">1</p>
            </div>
            <div className="w-10 h-10 bg-warning-50 rounded-lg flex items-center justify-center">
              <Clock className="w-5 h-5 text-warning-600" />
            </div>
          </div>
        </div>
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Completed</p>
              <p className="text-2xl font-bold text-gray-900">7</p>
            </div>
            <div className="w-10 h-10 bg-success-50 rounded-lg flex items-center justify-center">
              <CheckCircle className="w-5 h-5 text-success-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Recent Documents */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Recent Documents</h2>
          <a href="/dashboard/documents" className="text-sm text-solar-600 hover:text-solar-700">
            View all →
          </a>
        </div>

        <div className="space-y-3">
          {recentDocuments.map((doc) => (
            <div
              key={doc.id}
              className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
            >
              <div className="flex items-center gap-3">
                {getStatusIcon(doc.status)}
                <div>
                  <p className="text-sm font-medium text-gray-900">{doc.title}</p>
                  <p className="text-xs text-gray-500">{doc.date}</p>
                </div>
              </div>
              <div className="text-sm">
                {getStatusLabel(doc.status)}
              </div>
            </div>
          ))}
        </div>

        {recentDocuments.length === 0 && (
          <div className="text-center py-8">
            <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500">No documents yet</p>
            <p className="text-sm text-gray-400">Upload your first PDF to get started</p>
          </div>
        )}
      </div>
    </div>
  );
}
