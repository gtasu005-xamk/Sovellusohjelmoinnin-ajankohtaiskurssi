import {Link} from "react-router-dom";

type HeaderSpecs = {
    displayName: string;
    email: string;
    onLogout: () => void;
};

function Header({displayName, email, onLogout}: HeaderSpecs) {
    return (

        <header>
            <Link to="/">Etusivu</Link>
            <Link to="/sessions">Sessiot</Link>
            <Link to="/plans">Planit</Link>
            <Link to="/calendar">Kalenteri</Link>
            <Link to="/goals">Tavoitteet</Link>
            <Link to="/progress">Edistyminen</Link>
            <Link to="/insights">AI-Coach</Link>
            <Link to="/settings">Asetukset</Link>
            <span>{displayName} ({email})</span>
            <button type="button" 
                    onClick={onLogout}>
                    Kirjaudu ulos
            </button>
        </header>

    );
}

export default Header;
