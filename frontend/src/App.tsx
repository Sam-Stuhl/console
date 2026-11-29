import { lazy, Suspense } from 'react'
import { Link, NavLink, Route, Routes } from 'react-router-dom'
import { ConsoleMark } from './components/Logo'
import ContainerList from './pages/ContainerList'
import ContainerDetail from './pages/ContainerDetail'
import ProjectList from './pages/ProjectList'
import ProjectNew from './pages/ProjectNew'
import ProjectDetail from './pages/ProjectDetail'
import DeploymentDetail from './pages/DeploymentDetail'
import ValidateToml from './pages/ValidateToml'
import Settings from './pages/Settings'

// xterm is heavy and only this route needs it; keep it out of the main bundle.
const ProjectTerminal = lazy(() => import('./pages/ProjectTerminal'))

function NotFound() {
  return (
    <div className="rounded-box border border-error/40 px-4 py-3 font-mono text-sm">
      <span className="text-error">page not found </span>
      <Link to="/" className="text-accent hover:underline">
        back to projects
      </Link>
    </div>
  )
}

function navClass({ isActive }: { isActive: boolean }) {
  return `shrink-0 whitespace-nowrap font-mono text-xs transition-colors duration-150 sm:text-sm ${
    isActive ? 'text-base-content' : 'text-muted hover:text-base-content'
  }`
}

function App() {
  return (
    <div className="min-h-screen bg-base-200 text-base-content">
      <header className="border-b border-base-300">
        <div className="mx-auto flex h-12 w-full max-w-6xl items-center gap-4 px-4 sm:gap-6 sm:px-6">
          <NavLink to="/" className="flex items-center gap-2 font-mono text-sm font-medium">
            <ConsoleMark className="size-5 text-primary" />
            {/* the mark alone on a phone, so all four links fit beside it */}
            <span className="sr-only sm:not-sr-only">console</span>
          </NavLink>
          <nav className="-m-1 flex min-w-0 items-center gap-3 overflow-x-auto p-1 sm:m-0 sm:gap-4 sm:overflow-visible sm:p-0">
            <NavLink to="/" end className={navClass}>
              projects
            </NavLink>
            <NavLink to="/containers" end className={navClass}>
              containers
            </NavLink>
            <NavLink to="/validate" end className={navClass}>
              toml check
            </NavLink>
            <NavLink to="/settings" end className={navClass}>
              settings
            </NavLink>
          </nav>
        </div>
      </header>
      <main className="mx-auto w-full max-w-6xl px-4 py-6 sm:px-6">
        <Routes>
          <Route path="/" element={<ProjectList />} />
          <Route path="/projects/new" element={<ProjectNew />} />
          <Route path="/projects/:id" element={<ProjectDetail />} />
          <Route
            path="/projects/:id/terminal"
            element={
              <Suspense
                fallback={<div className="skeleton h-[70vh] w-full rounded-box" />}
              >
                <ProjectTerminal />
              </Suspense>
            }
          />
          <Route
            path="/projects/:id/deployments/:deploymentId"
            element={<DeploymentDetail />}
          />
          <Route path="/validate" element={<ValidateToml />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/containers" element={<ContainerList />} />
          <Route path="/containers/:id" element={<ContainerDetail />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
