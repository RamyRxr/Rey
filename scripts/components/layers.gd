class_name Layers
extends RefCounted
## The physics layers everything collides on, as bits. scripts/tools/room_builder.gd uses the first
## four for the rooms; the hitboxes and hurtboxes of combat use the rest.

const WORLD: int = 1            ## Level geometry.
const HAZARD: int = 2           ## Thorns.
const PLAYER: int = 4           ## Rey's body.
const PLATFORM: int = 8         ## Thin platforms Rey can drop through.
const PLAYER_HURTBOX: int = 16  ## Where Rey can be hit.
const ENEMY_HURTBOX: int = 32   ## Where enemies (and practice dummies) can be hit.
const PLAYER_HITBOX: int = 64   ## Rey's dagger.
const ENEMY_HITBOX: int = 128   ## What hurts Rey: an enemy's body or attack.
const LADDER: int = 256         ## Ladders Rey can climb.
