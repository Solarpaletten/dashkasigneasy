'use client';

import Link from 'next/link';
import { useState, useCallback } from 'react';
import { Upload, Shield, Zap, CreditCard, FileText, Check } from 'lucide-react';

export default function LandingPage() {
  const [isDragging, setIsDragging] = useState(false);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    // TODO: Handle file upload
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      console.log('Dropped files:', files);
    }
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo */}
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-solar-500 rounded-lg flex items-center justify-center">
                <FileText className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold text-gray-900">
                DASHKA <span className="text-solar-500">SIGN</span>
              </span>
            </div>

            {/* Navigation */}
            <nav className="hidden md:flex items-center gap-6">
              <Link href="#features" className="text-gray-600 hover:text-gray-900 text-sm">
                Features
              </Link>
              <Link href="#pricing" className="text-gray-600 hover:text-gray-900 text-sm">
                Pricing
              </Link>
              <Link href="/login" className="text-gray-600 hover:text-gray-900 text-sm">
                Login
              </Link>
              <Link
                href="/register"
                className="btn-primary"
              >
                Get Started Free
              </Link>
            </nav>

            {/* Mobile menu button */}
            <button className="md:hidden p-2 text-gray-600">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1">
        <section className="py-16 lg:py-24">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center max-w-3xl mx-auto mb-12">
              <h1 className="text-4xl lg:text-5xl font-bold text-gray-900 mb-6">
                Sign Documents
                <span className="text-gradient block">Fast, Secure, Affordable</span>
              </h1>
              <p className="text-lg text-gray-600 mb-8">
                Modern e-signing platform with clean signatures. No visible dates or metadata on your documents.
                Fully EU compliant with PAdES cryptographic signatures.
              </p>
            </div>

            {/* Upload Zone */}
            <div className="max-w-2xl mx-auto mb-16">
              <div
                className={`upload-zone ${isDragging ? 'dragover' : ''}`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
              >
                <Upload className="w-12 h-12 text-gray-400 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  Drag & drop your PDF here
                </h3>
                <p className="text-sm text-gray-500 mb-4">
                  or click to browse files (PDF, up to 30MB)
                </p>
                <input
                  type="file"
                  accept=".pdf"
                  className="hidden"
                  id="file-upload"
                />
                <label
                  htmlFor="file-upload"
                  className="btn-primary cursor-pointer"
                >
                  Choose File
                </label>
              </div>
            </div>

            {/* Features Grid */}
            <div id="features" className="grid md:grid-cols-3 gap-8 mb-16">
              <div className="card text-center">
                <div className="w-12 h-12 bg-solar-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                  <Shield className="w-6 h-6 text-solar-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  PAdES Signatures
                </h3>
                <p className="text-gray-600 text-sm">
                  Cryptographic signatures embedded inside PDF. Clean visual signatures without dates or metadata.
                </p>
              </div>

              <div className="card text-center">
                <div className="w-12 h-12 bg-success-50 rounded-xl flex items-center justify-center mx-auto mb-4">
                  <Check className="w-6 h-6 text-success-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  EU Compliant
                </h3>
                <p className="text-gray-600 text-sm">
                  eIDAS compatible. Meets German and EU requirements for electronic signatures.
                </p>
              </div>

              <div className="card text-center">
                <div className="w-12 h-12 bg-accent-400/20 rounded-xl flex items-center justify-center mx-auto mb-4">
                  <Zap className="w-6 h-6 text-accent-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  Super Fast
                </h3>
                <p className="text-gray-600 text-sm">
                  Upload, sign, and download in seconds. No complex workflows.
                </p>
              </div>
            </div>

            {/* Pricing */}
            <div id="pricing" className="max-w-4xl mx-auto">
              <h2 className="text-3xl font-bold text-center text-gray-900 mb-8">
                Simple, Affordable Pricing
              </h2>
              
              <div className="grid md:grid-cols-3 gap-6">
                {/* Free Plan */}
                <div className="card">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Free</h3>
                  <div className="text-3xl font-bold text-gray-900 mb-4">
                    €0 <span className="text-sm font-normal text-gray-500">/month</span>
                  </div>
                  <ul className="space-y-3 mb-6 text-sm text-gray-600">
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      3 documents/month
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      PAdES signatures
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      30 day storage
                    </li>
                  </ul>
                  <button className="btn-secondary w-full">Start Free</button>
                </div>

                {/* Standard Plan - Popular */}
                <div className="card border-solar-500 border-2 relative">
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-solar-500 text-white text-xs font-medium px-3 py-1 rounded-full">
                    Popular
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Standard</h3>
                  <div className="text-3xl font-bold text-gray-900 mb-4">
                    €5 <span className="text-sm font-normal text-gray-500">/month</span>
                  </div>
                  <ul className="space-y-3 mb-6 text-sm text-gray-600">
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      Unlimited documents
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      Stamps & text signatures
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      Send for signature
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      90 day storage
                    </li>
                  </ul>
                  <button className="btn-primary w-full">Get Started</button>
                </div>

                {/* Business Plan */}
                <div className="card">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Business</h3>
                  <div className="text-3xl font-bold text-gray-900 mb-4">
                    €15 <span className="text-sm font-normal text-gray-500">/month</span>
                  </div>
                  <ul className="space-y-3 mb-6 text-sm text-gray-600">
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      Everything in Standard
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      API access
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      Team (up to 5)
                    </li>
                    <li className="flex items-center gap-2">
                      <Check className="w-4 h-4 text-success-500" />
                      Priority support
                    </li>
                  </ul>
                  <button className="btn-secondary w-full">Contact Sales</button>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="w-6 h-6 bg-solar-500 rounded flex items-center justify-center">
                <FileText className="w-4 h-4 text-white" />
              </div>
              <span className="text-sm text-gray-600">
                © 2025 DASHKA SIGN EASY. All rights reserved.
              </span>
            </div>
            <div className="flex items-center gap-6 text-sm text-gray-500">
              <Link href="/privacy" className="hover:text-gray-900">Privacy</Link>
              <Link href="/terms" className="hover:text-gray-900">Terms</Link>
              <Link href="/imprint" className="hover:text-gray-900">Imprint</Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
