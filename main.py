import typer
import glob
import os
import retriever
import ingest as ingest_module
import qa

app = typer.Typer(help="research-paper-qa — Ingest research papers. Ask questions. Get cited answers.")


@app.command()
def ingest(
    pdf_path: str = typer.Argument(..., help="Path to PDF file or glob pattern"),
    name: str = typer.Option(None, help="Collection name (defaults to filename)"),
):
    paths = glob.glob(pdf_path)
    if not paths:
        paths = [pdf_path]
    for path in paths:
        try:
            ingest_module.ingest(path, name if len(paths) == 1 else None)
        except FileNotFoundError as e:
            typer.echo(str(e), err=True)
        except Exception as e:
            typer.echo(f"Error ingesting {path}: {e}", err=True)


@app.command()
def ask(question: str = typer.Argument(..., help="Question to ask across ingested papers")):
    collections = retriever.list_collections()
    if not collections:
        typer.echo("No papers ingested yet. Run: python main.py ingest <pdf>", err=True)
        raise typer.Exit(1)

    try:
        print("Retrieving top-5 chunks ...")
        chunks = retriever.retrieve(question)
        if not chunks:
            typer.echo("No relevant chunks found.")
            return
        prompt = qa.build_prompt(question, chunks)
        answer = qa.ask_llm(prompt)
        qa.format_and_print(answer, chunks)
    except RuntimeError as e:
        typer.echo(str(e), err=True)
        raise typer.Exit(1)


@app.command(name="list")
def list_papers():
    collections = retriever.list_collections()
    if not collections:
        typer.echo("No papers ingested yet.")
        return
    typer.echo("Ingested papers:")
    for name in collections:
        typer.echo(f"  {name}")


if __name__ == "__main__":
    app()
