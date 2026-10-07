import "./globals.css";
import Navbar from "@/components/Navbar";

export const metadata = {
  title: "PaperToData",
  description: "Upload a bill or resume and it reads the details for you.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-800">
        <Navbar />
        <main className="mx-auto max-w-5xl px-4 py-8">{children}</main>
      </body>
    </html>
  );
}