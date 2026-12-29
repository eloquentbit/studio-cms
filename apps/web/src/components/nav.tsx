import { Link } from "@tanstack/react-router";

export const Nav = () => (
  <nav className="mb-8 flex gap-4 border-b pb-4 text-sm">
    <Link to="/catalogue">Catalogue</Link>
    <Link to="/cms">CMS</Link>
    <Link to="/walkthrough">Walkthrough</Link>
  </nav>
);
