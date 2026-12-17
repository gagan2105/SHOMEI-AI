import { StrictMode } from "react"
import { createRoot } from "react-dom/client"
import { createBrowserRouter, RouterProvider } from "react-router-dom"
import RootLayout from "@/app/layout"
import LandingPage from "@/app/landing"
import DashboardShell from "@/app/dashboard"
import LoginPage from "@/app/auth/login"
import RegisterPage from "@/app/auth/register"
import ForgotPasswordPage from "@/app/auth/forgot-password"

import "@/styles/globals.css"

const router = createBrowserRouter([
  {
    path: "/",
    element: <RootLayout />,
    children: [
      { index: true, element: <LandingPage /> },
      { path: "login", element: <LoginPage /> },
      { path: "register", element: <RegisterPage /> },
      { path: "forgot-password", element: <ForgotPasswordPage /> },
      { path: "dashboard", element: <DashboardShell /> },
      { path: "documents", element: <DashboardShell /> },
      { path: "reconciliation", element: <DashboardShell /> },
      { path: "investigation", element: <DashboardShell /> },
      { path: "blockchain", element: <DashboardShell /> },
      { path: "slm", element: <DashboardShell /> },
    ],
  },
])

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>,
)
