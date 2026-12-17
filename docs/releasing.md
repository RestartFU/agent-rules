# Releasing

1. Update both plugin manifest versions and the changelog together. Validate both marketplace manifests and test installation from the candidate checkout.
2. Run the integration suite and update any measured evaluation results affected by the changes.
3. Before making the repository public, audit the candidate tree and the history of every branch and tag that would become public. Check for transcripts, credentials, private host details, and incidental author or committer information. Review the repository description, topics, and license.
4. After the candidate lands, tag the tested commit as `v<version>` and cut the GitHub release using the changelog entry. Apply any visibility change separately when the owner is ready to publish.
