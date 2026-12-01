/// The text of the Method window (FR-011).
/// Wording copied from `_system/apps/dashboard/templates/method.html`, the dashboard's /method page.
public enum MethodText {
    public static let markdown = """
    # Three loops

    Three loops write and maintain the pages of this wiki: capture, inspect and resolve. The AI does the bookkeeping. Humans supply the sources and decide.

    ## Capture

    A human drops a raw source into the inbox, such as interview notes, a transcript or a ticket. The AI grills it against the wiki, turns it into typed, linked pages and records where each page came from.

    **In:** a raw source. **Out:** new or updated pages, and the questions the source leaves open.

    ## Inspect

    The wiki is checked against fixed rules, after each capture, at intervals or on request. Findings such as contradictions, broken links or untestable requirements become questions.

    **In:** the pages as they stand. **Out:** findings, as questions.

    ## Resolve

    A human picks an open Issue, discusses it with the AI and decides it. The AI applies the decision to the pages or their rules. The Issue ends resolved, or wontfix when the human decides not to act on it.

    **In:** an open Issue. **Out:** the decision, applied to the pages, and the Issue closed.

    ## How they feed each other

    Capture and inspect feed resolve with the questions they raise. Resolve feeds the pages, and the next capture and inspection start from those pages.
    """
}
