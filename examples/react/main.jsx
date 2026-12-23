import "@johnmorrisdotca/michroma-jp";
import { createRoot } from "react-dom/client";

function Title({ children, kana }) {
  return (
    <>
      <h1 style={{ fontFamily: "'Microma JP', sans-serif", fontWeight: 700 }}>{children}</h1>
      <p style={{ fontFamily: "'Microma JP', sans-serif", fontWeight: 400 }}>{kana}</p>
    </>
  );
}

createRoot(document.getElementById("app")).render(<Title kana="ホライズン">HORIZON</Title>);
