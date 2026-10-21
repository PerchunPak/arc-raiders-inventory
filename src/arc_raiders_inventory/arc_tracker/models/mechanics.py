from __future__ import annotations

import typing as t

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel

RecoilPoint: t.TypeAlias = tuple[
    float, float, float, float, t.Literal["linear", "cubic"]
]


class StanceDispersion(ArcTrackerModel, frozen=True):
    ads_duration: float | None = None
    ads_fire_dispersion_multiplier: float | None = None
    ads_recovery_multiplier: float | None = None
    ads_scale: float | None = None
    dispersion: float | None = None
    fire_dispersion_multiplier: float | None = None
    override_ads_dispersion: bool | None = None
    override_recovery_speed: bool | None = None
    recovery_speed: float | None = None
    unset: list[str]


class MechanicsWeaponDispersionPerStance(ArcTrackerModel, frozen=True):
    crouch_moving: StanceDispersion
    crouching: StanceDispersion
    falling: StanceDispersion
    sprinting: StanceDispersion
    stand_moving: StanceDispersion
    standing: StanceDispersion
    uncontrollable: StanceDispersion


class MechanicsWeaponBaseMultiShotPattern(ArcTrackerModel, frozen=True):
    from_default: list[str] | None = None
    grow: float
    min_size: float
    move: float


class MechanicsWeaponBaseLooping(ArcTrackerModel, frozen=True):
    entry_sec: float
    exit_sec: float
    from_animation: list[str] | None = None
    loop_sec: float
    per_loop: int | None = None


class MechanicsWeaponBaseMultiShot(ArcTrackerModel, frozen=True):
    extra: float
    frac: float
    half_offset: bool
    projectiles: int


class MechanicsWeaponPerksOps(ArcTrackerModel, frozen=True):
    add: float | None = None
    add_multiply: float | None = None
    multiply: float | None = None
    stat: str


class MechanicsAugmentContentsAuxiliary(ArcTrackerModel, frozen=True):
    empty_text: dict[str, str]
    kind: str


class MechanicsWeaponBaseRangeByDispersion(ArcTrackerModel, frozen=True):
    from_default: list[str]
    high_dispersion: float
    high_range_m: float
    low_dispersion: float
    low_range_m: float


class MechanicsWeaponFiringDamageRamp(ArcTrackerModel, frozen=True):
    curve: list[tuple[float, float]]
    decay_per_sec: float
    per_hit: float


class MechanicsWeaponFiringPenetration(ArcTrackerModel, frozen=True):
    depth_m: float
    max_hits: int
    per_hit_multiplier: float


class MechanicsAugmentContentsSafePocket(ArcTrackerModel, frozen=True):
    description: dict[str, str]
    kind: str
    name: dict[str, str]


class MechanicsModModifiers(ArcTrackerModel, frozen=True):
    amount: float
    benefit: str
    direction: str
    stat: str
    unit: str


class MechanicsModOps(ArcTrackerModel, frozen=True):
    add: float | None = None
    add_multiply: float | None = None
    stat: str


class MechanicsWeaponRecoil(ArcTrackerModel, frozen=True):
    ads_gain_multiplier: float | None = None
    lerp_speed: float
    pitch: list[RecoilPoint]
    pitch_procedural_range: tuple[float, float] | None = None
    procedural_swing_speed: float | None = None
    recovery_delay: float | None = None
    recovery_speed: float | None = None
    sample_count: int | None = None
    unset: list[str]
    yaw: list[RecoilPoint]
    yaw_procedural_range: tuple[float, float] | None = None


class MechanicsWeaponDispersion(ArcTrackerModel, frozen=True):
    ads_duration: float | None = None
    ads_recovery_multiplier: float | None = None
    ads_scale: float
    fire_gain: list[RecoilPoint]
    fire_max: float | None = None
    linear_recovery: bool | None = None
    max: float
    min: float | None = None
    per_stance: MechanicsWeaponDispersionPerStance
    pop_max: float | None = None
    pop_recovery_speed: float | None = None
    recovery_speed: float
    unset: list[str] | None = None
    velocity: float | None = None
    velocity_max: float | None = None
    velocity_recovery: float | None = None


class MechanicsWeaponBase(ArcTrackerModel, frozen=True):
    ads_time_sec: float | None = None
    bullet_radius: float | None = None
    burn_rate: float | None = None
    burst_size: int | None = None
    clip_size: int
    clip_size_from: str | None = None
    cooldown_sec: float | None = None
    fire_power: float
    fire_rate: float
    hits_for_full_damage: int | None = None
    looping: MechanicsWeaponBaseLooping | None = None
    multi_shot: list[MechanicsWeaponBaseMultiShot] | None = None
    multi_shot_pattern: MechanicsWeaponBaseMultiShotPattern
    non_arc_impact_damage: float | None = None
    physical_damage: float
    projectiles_per_shot: int | None = None
    range_by_dispersion: MechanicsWeaponBaseRangeByDispersion | None = None
    reload_time_sec: float


class MechanicsWeaponArc(ArcTrackerModel, frozen=True):
    armor_multiplier: float
    propagation_multiplier: float | None = None
    weak_spot_multiplier: float | None = None


class MechanicsWeaponPerks(ArcTrackerModel, frozen=True):
    block_sprint: bool | None = None
    firing_mode: str | None = None
    node: str
    ops: list[MechanicsWeaponPerksOps]


class MechanicsWeaponFiring(ArcTrackerModel, frozen=True):
    aimed_settle_sec: float | None = None
    charge_sec: float | None = None
    damage_ramp: MechanicsWeaponFiringDamageRamp | None = None
    first_charge_sec: float | None = None
    first_shot_delay_sec: float | None = None
    from_default: list[str] | None = None
    hip_extra_sec: float | None = None
    kind: str
    min_burst: int | None = None
    no_hip_extra_in_combat: bool | None = None
    penetration: MechanicsWeaponFiringPenetration | None = None
    per_extra_shot_sec: float | None = None
    trigger_delay_aimed_sec: float | None = None
    trigger_delay_sec: float | None = None


class MechanicsWeaponOnHit(ArcTrackerModel, frozen=True):
    damage_per_tick: float
    damage_type: str
    duration_refresh: str
    duration_sec: float
    effect: str
    ignores_hit_multipliers: bool
    period_reset: str
    period_sec: float
    stack_limit: int
    stacking: str
    tick_on_apply: bool


class MechanicsAugmentSlots(ArcTrackerModel, frozen=True):
    backpack: int
    grenade: int | None = None
    melee: int
    quick_use: int
    safe_pocket: int | None = None
    shield: int
    weapon: int


class MechanicsAugmentContents(ArcTrackerModel, frozen=True):
    auxiliary: MechanicsAugmentContentsAuxiliary
    safe_pocket: MechanicsAugmentContentsSafePocket | None = None


class MechanicsAugmentPerks(ArcTrackerModel, frozen=True):
    description: dict[str, str]
    id: str
    name: dict[str, str]
    values: list[float]


class MechanicsAugmentIntegrated(ArcTrackerModel, frozen=True):
    asset: str
    cooldown_sec: float
    description: dict[str, str]
    initial_amount: int
    max_amount: int
    name: dict[str, str]


class MechanicsGadget(ArcTrackerModel, frozen=True):
    activation_cost: float | None = None
    continuous_cost: float | None = None
    noise_range_m: float | None = None


class MechanicsClassification(ArcTrackerModel, frozen=True):
    category: str
    drop_enemy: list[str] | None = None
    drop_type: list[str] | None = None
    item_type: list[str] | None = None
    quest_groups: list[str] | None = None
    theme: list[str] | None = None


class MechanicsUse(ArcTrackerModel, frozen=True):
    downed_stabilize_sec: float | None = None
    effect_seconds: float | None = None
    healing: float | None = None
    healing_over_seconds: float | None = None
    shield_recharge: float | None = None
    shield_recharge_per_second: float | None = None
    stabilizes_downed: bool | None = None
    use_time_sec: float


class MechanicsCard(ArcTrackerModel, frozen=True):
    arc_stun_sec: float | None = None
    damage: float | None = None
    damage_over_time: float | None = None
    duration_sec: float | None = None
    heal_capacity: float | None = None
    healing: float | None = None
    healing_over_time: float | None = None
    health: float | None = None
    homing_range_m: float | None = None
    illumination_radius_m: float | None = None
    radius_m: float | None = None
    raider_stun_sec: float | None = None
    range_m: float | None = None
    safe_fall_height_m: float | None = None
    shield_recharge: float | None = None
    shield_recharge_over_time: float | None = None
    stamina: float | None = None
    stamina_drain: float | None = None
    stamina_regen: float | None = None
    timer_sec: float | None = None
    trigger_radius_m: float | None = None
    use_time_sec: float | None = None


class MechanicsKey(ArcTrackerModel, frozen=True):
    map: str | None = None
    map_source: str | None = None
    map_tag: str | None = None


class MechanicsMod(ArcTrackerModel, frozen=True):
    modifiers: list[MechanicsModModifiers]
    ops: list[MechanicsModOps] | None = None


class MechanicsWeapon(ArcTrackerModel, frozen=True):
    ammo_item: str
    arc: MechanicsWeaponArc | None = None
    base: MechanicsWeaponBase
    damage_falloff: list[tuple[float, float]] | None = None
    dispersion: MechanicsWeaponDispersion
    equip_time_sec: float | None = None
    fire_rate_modifier: str | None = None
    firing: MechanicsWeaponFiring | None = None
    headshot_multiplier: float
    headshot_multiplier_from: str | None = None
    modifiers: dict[str, float] | None = None
    on_hit: list[MechanicsWeaponOnHit] | None = None
    perks: list[MechanicsWeaponPerks] | None = None
    projectile_gravity_scale: float
    projectile_gravity_scale_from: str | None = None
    projectile_initial_speed_ms: float
    projectile_radius_m: float
    quality_tier: int | None = None
    recoil: MechanicsWeaponRecoil
    stat_bar_offsets: dict[str, float] | None = None
    tier: int | None = None
    unequip_time_sec: float | None = None


class MechanicsDeployable(ArcTrackerModel, frozen=True):
    arming_time_sec: float | None = None
    charge_timer_sec: float | None = None
    deploy_range_m: float | None = None
    deployment_time_sec: float | None = None
    detection_range_m: float | None = None
    effect_interval_sec: float | None = None
    max_health: float | None = None


class MechanicsThrowable(ArcTrackerModel, frozen=True):
    charge_timer_sec: float | None = None
    detonation_delay_sec: float | None = None
    effect_duration_sec: float | None = None
    ignition_delay_sec: float | None = None
    max_health: float | None = None
    tag_range_m: float | None = None
    vision_block_radius_m: float | None = None


class MechanicsAugment(ArcTrackerModel, frozen=True):
    contents: MechanicsAugmentContents | None = None
    integrated: list[MechanicsAugmentIntegrated] | None = None
    largest_shield: str
    max_weight_kg: float | None = None
    perks: list[MechanicsAugmentPerks] | None = None
    slots: MechanicsAugmentSlots


class MechanicsPickup(ArcTrackerModel, frozen=True):
    amount: int | None = None
    max: int | None = None
    min: int | None = None


class MechanicsShield(ArcTrackerModel, frozen=True):
    charge: float
    charge_per_plate: float
    damage_reduction_percent: float
    movement_speed_percent: float | None = None
    plates: int


class Mechanics(ArcTrackerModel, frozen=True):
    augment: MechanicsAugment | None = None
    card: MechanicsCard | None = None
    classification: MechanicsClassification
    deployable: MechanicsDeployable | None = None
    gadget: MechanicsGadget | None = None
    key: MechanicsKey | None = None
    mod: MechanicsMod | None = None
    partial: list[str] | None = None
    pickup: MechanicsPickup | None = None
    shield: MechanicsShield | None = None
    throwable: MechanicsThrowable | None = None
    use: MechanicsUse | None = None
    weapon: MechanicsWeapon | None = None
