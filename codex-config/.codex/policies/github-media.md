# GitHub committed image media

- For committed image media embedded in GitHub issue or pull-request Markdown,
  do not use `raw.githubusercontent.com` or tokenized download URLs in private
  repositories. Use a commit-pinned repository-relative source:
  `../blob/<full-commit-sha>/<repository-relative-path>?raw=true`.
- Embed downscaled review copies, not full-resolution captures. Large images in
  private repositories load slowly and can appear broken. Aim for about 110 KB
  and stay under 200 KB per embed, for example:
  `sips -Z 1311 -s format jpeg -s formatOptions 85 <original> --out <copy>`.
  Commit the copies with the originals and link the originals for full detail.
- Before publishing or updating GitHub Markdown with committed media, verify
  each target exists at the pinned commit. After the mutation, re-read the
  artifact and confirm the expected embed count and zero forbidden raw-host
  URLs. When an authenticated browser is available, reload the page and confirm
  every embedded image rendered (`naturalWidth > 0`); otherwise report that gap.
