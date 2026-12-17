import { Link } from "react-router-dom";
import { Compass } from "lucide-react";

export default function NotFound() {
  return (
    <div className="state" style={{ paddingTop: "4rem" }}>
      <div className="icon"><Compass size={30} /></div>
      <h1>Page not found</h1>
      <p className="muted">The page you are looking for does not exist.</p>
      <Link className="btn btn-primary" to="/">Go to the home page</Link>
    </div>
  );
}
