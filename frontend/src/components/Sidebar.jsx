import React from "react";
import { NavLink, useNavigate } from "react-router-dom";

import {
  LayoutDashboard,
  FileText,
  FileCheck,
  ScanSearch,
  AlertCircle,
  History,
  LogOut,
  X
} from "lucide-react";

function Sidebar({ menuOpen, setMenuOpen }) {
  const navigate = useNavigate();

  const menu = [
    {
      name: "Dashboard",
      path: "/dashboard",
      icon: LayoutDashboard
    },
    {
      name: "Invoices",
      path: "/invoices",
      icon: FileText
    },
    {
      name: "Invoice Analysis",
      path: "/analysis",
      icon: ScanSearch
    },
    {
      name: "Disputes",
      path: "/disputes",
      icon: AlertCircle
    },
    {
      name: "Audit Logs",
      path: "/audit-logs",
      icon: History
    }
  ];

  function logout() {
    localStorage.removeItem("user");
    navigate("/");
  }

  return (
    <aside
      className={`fixed top-0 left-0 h-screen w-64
      bg-slate-900 text-white z-50 flex flex-col
      transition-transform duration-300
      lg:translate-x-0
      ${menuOpen ? "translate-x-0" : "-translate-x-full"}`}
    >

      {/* Logo */}
      <div className="p-5 border-b border-slate-700">

        <div className="flex items-center gap-3">

          <FileCheck size={30} className="shrink-0" />

          <div className="flex-1">
            <h1 className="font-bold text-base">
              Invoice Intelligence
            </h1>

            <p className="text-xs text-slate-400">
              Management Platform
            </p>
          </div>

          <button
            className="lg:hidden"
            onClick={() => setMenuOpen(false)}
            aria-label="Close menu"
          >
            <X size={22} />
          </button>

        </div>

      </div>

      {/* Menu */}
      <div className="p-4 flex-1 overflow-y-auto">

        <p className="text-xs text-slate-400 mb-4">
          MAIN MENU
        </p>

        {menu.map((item) => (

          <NavLink
            key={item.path}
            to={item.path}
            onClick={() => setMenuOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 p-3 mb-2
              rounded-lg text-sm ${
                isActive
                  ? "bg-blue-600"
                  : "hover:bg-slate-800"
              }`
            }
          >
            <item.icon size={20} />

            {item.name}

          </NavLink>

        ))}

      </div>

      {/* Logout */}
      <button
        onClick={logout}
        className="flex items-center gap-3 p-5
        border-t border-slate-700 hover:bg-slate-800"
      >
        <LogOut size={20} />
        Logout
      </button>

    </aside>
  );
}

export default Sidebar;