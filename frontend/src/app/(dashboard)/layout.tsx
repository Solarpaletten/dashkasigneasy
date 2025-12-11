import Link from 'next/link';
import { FileText, Home, PenTool, Stamp, CreditCard, Settings, LogOut, Menu } from 'lucide-react';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <aside className="hidden lg:flex lg:flex-col w-64 bg-white border-r border-gray-200">
        {/* Logo */}
        <div className="h-16 flex items-center px-6 border-b border-gray-200">
          <Link href="/dashboard" className="flex items-center gap-2">
            <div className="w-8 h-8 bg-solar-500 rounded-lg flex items-center justify-center">
              <FileText className="w-5 h-5 text-white" />
            </div>
            <span className="text-lg font-bold text-gray-900">
              DASHKA <span className="text-solar-500">SIGN</span>
            </span>
          </Link>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-4 py-6 space-y-1">
          <Link
            href="/dashboard"
            className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-gray-900 bg-solar-50 text-solar-700"
          >
            <Home className="w-5 h-5" />
            Dashboard
          </Link>
          <Link
            href="/dashboard/documents"
            className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-gray-600 hover:bg-gray-100 hover:text-gray-900"
          >
            <FileText className="w-5 h-5" />
            Documents
          </Link>
          <Link
            href="/dashboard/signatures"
            className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-gray-600 hover:bg-gray-100 hover:text-gray-900"
          >
            <PenTool className="w-5 h-5" />
            Signatures
          </Link>
          <Link
            href="/dashboard/stamps"
            className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-gray-600 hover:bg-gray-100 hover:text-gray-900"
          >
            <Stamp className="w-5 h-5" />
            Stamps
          </Link>
          <Link
            href="/dashboard/billing"
            className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-gray-600 hover:bg-gray-100 hover:text-gray-900"
          >
            <CreditCard className="w-5 h-5" />
            Billing
          </Link>
        </nav>

        {/* Bottom section */}
        <div className="px-4 py-4 border-t border-gray-200 space-y-1">
          <Link
            href="/dashboard/settings"
            className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-gray-600 hover:bg-gray-100 hover:text-gray-900"
          >
            <Settings className="w-5 h-5" />
            Settings
          </Link>
          <button className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-gray-600 hover:bg-gray-100 hover:text-gray-900 w-full">
            <LogOut className="w-5 h-5" />
            Logout
          </button>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col">
        {/* Top bar */}
        <header className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-6">
          {/* Mobile menu button */}
          <button className="lg:hidden p-2 text-gray-600">
            <Menu className="w-6 h-6" />
          </button>

          {/* Search (placeholder) */}
          <div className="hidden md:block flex-1 max-w-md">
            <input
              type="text"
              placeholder="Search documents..."
              className="input"
            />
          </div>

          {/* User menu */}
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">Free Plan</span>
            <div className="w-8 h-8 bg-solar-100 rounded-full flex items-center justify-center">
              <span className="text-sm font-medium text-solar-700">U</span>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 p-6">
          {children}
        </main>
      </div>
    </div>
  );
}
