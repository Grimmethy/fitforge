# fitforge

Generates an enclosure that fits the parts of a device configuration: reads a parts list and its
layout (positions, rotations, parents), the part models and their sizes, and builds a printable
shell around them with wall thickness, clearances, mounting bosses, openings for ports, cameras,
optics and buttons, and split lines for printing. Reusable for any hardware project.

Built on build123d (same engine as cadforge). Inputs follow the bomforge format and the
`cad/<config>.layout.yaml` layout format defined by the bomforge part-swap feature.

Status: planning. No code yet.
