import { Link } from "react-router-dom";

function Navbar() {
    return (
        <nav
            className="
      fixed
      top-0
      left-0
      right-0
      z-50

      bg-white/10
      backdrop-blur-md

      border-b
      border-white/20

      flex
      justify-between
      items-center

      px-8
      py-4
      text-white
      "
        >
            <h1
                className="
        text-2xl
        font-bold
        tracking-wide
        "
            >
                SportSphere AI
            </h1>

            <div className="flex gap-8">

                <Link
                    to="/"
                    className="
          hover:text-yellow-400
          transition
          "
                >
                    Home
                </Link>

                <Link
                    to="/prediction"
                    className="
          hover:text-yellow-400
          transition
          "
                >
                    Prediction
                </Link>

            </div>

        </nav>
    );
}

export default Navbar;