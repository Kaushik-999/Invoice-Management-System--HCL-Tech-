import React from "react";
import { Menu, CircleUserRound } from "lucide-react";

function Navbar({ setMenuOpen }) {
  return (
    <header className="sticky top-0 z-30 bg-white
      border-b border-gray-200 px-3 sm:px-6 py-4
      flex items-center justify-between gap-3">

      <div className="flex items-center gap-3">

        {/* Mobile menu */}
        <button
          onClick={() => setMenuOpen(true)}
          className="lg:hidden p-2 rounded-lg
          hover:bg-gray-100"
          aria-label="Open menu"
        >
          <Menu size={24} />
        </button>

        <div>

          <h2 className="text-sm sm:text-base
            md:text-lg font-semibold">
            Invoice Management System
          </h2>

          <p className="hidden sm:block
            text-xs sm:text-sm text-gray-500">
            Accounts Payable Operations
          </p>

        </div>

      </div>

      {/* User profile */}
      <div className="flex items-center gap-3 shrink-0">

        <CircleUserRound
          size={30}
          className="text-gray-500"
        />

        <div className="hidden md:block">

          <p className="text-sm font-semibold">
            Administrator
          </p>

          <p className="text-xs text-gray-500">
            Accounts Payable
          </p>

        </div>

      </div>

    </header>
  );
}

export default Navbar;