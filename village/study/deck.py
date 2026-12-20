"""The wooden deck with a pair of lead holes under every house board."""

import trimesh

from .geometry import base_meshes, from_trimesh, terrace_mesh, to_trimesh
from .model import WIRE_HOLE_DIAMETER, wire_slots


def drilled_deck(houses, params):
    """Return the deck boards with the IN and OUT holes drilled through every layer."""
    deck = base_meshes(params)
    terrace = terrace_mesh(houses, params)
    if terrace is not None:
        deck.append(terrace)
    cutters = []
    for house in houses:
        if not house.floor_pocket:
            continue
        for x,y in wire_slots(house):
            # Reach through an underside crosspiece as well as the two rear layers.
            drill = trimesh.creation.cylinder(radius=WIRE_HOLE_DIAMETER/2, height=38, sections=24)
            drill.apply_translation((house.x+x, house.y+y, params.base_height))
            cutters.append(drill)

    boards = []
    for mesh in deck:
        board = to_trimesh(mesh)
        nearby = [c for c in cutters if (c.bounds[0] < board.bounds[1]).all()
                  and (board.bounds[0] < c.bounds[1]).all()]
        if nearby:
            board = trimesh.boolean.difference([board, *nearby], engine="manifold")
        drilled = from_trimesh(board)
        drilled.attributes.update(mesh.attributes)
        drilled.name = mesh.name
        boards.append(drilled)
    return boards
