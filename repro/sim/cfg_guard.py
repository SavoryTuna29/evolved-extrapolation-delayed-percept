"""Strict config building for j2-family launchers (lead 12-02, after the batch 10 bug: designs/b10_deviations.md C3).

expR.base_cfg (frozen in earlier batches) silently DROPS every key that is not a field of expR's Config2 (imported from
sim2.py). A launcher that uses a copied simulator with new fields (sim2_b5.py etc.) therefore loses those switches
without any error. strict_base_cfg builds the same dict but RAISES on any key from the arm's `extra` settings that the
target Config2 does not know. Every new launcher installs it:

    import expR, cfg_guard
    from sim2_b5 import Config2
    cfg_guard.install(expR, Config2)      # expR.base_cfg is now strict and filters against sim2_b5's Config2

Keys that come from the frozen founder spec (spec["cfg"]) and are unknown to Config2 are still dropped, as before
(they are legacy fields of the archive, not experimental switches); only the experimenter's `extra` keys are checked.
"""


class UnknownConfigField(KeyError):
    pass


def make_strict(expR_module, Config2):
    def strict_base_cfg(spec, islands, tox, seed, st_T, extra=None):
        fields = Config2.__dataclass_fields__
        bad = sorted(k for k in (extra or {}) if k not in fields)
        if bad:
            raise UnknownConfigField(f"config keys not in {Config2.__module__}.Config2 (would be silently dropped): {bad}")
        c = dict(spec["cfg"])
        c.update(expR_module.FROZEN)
        c.update(expR_module.PINNED)
        c.update(islands=islands, n_worlds=len(islands), worlds_expanded=True, init_agents=1, seed=seed,
                 st_tox=float(tox), st_T=int(st_T))
        if extra:
            c.update(extra)
        return {kk: v for kk, v in c.items() if kk in fields}
    return strict_base_cfg


def install(expR_module, Config2, launcher_globals=None):
    """Make expR.base_cfg strict against Config2. If the launcher imported base_cfg by name (from expR import
    base_cfg), pass its globals() so that name is replaced too."""
    strict = make_strict(expR_module, Config2)
    expR_module.Config2 = Config2
    expR_module.base_cfg = strict
    if launcher_globals is not None and "base_cfg" in launcher_globals:
        launcher_globals["base_cfg"] = strict
    return strict
