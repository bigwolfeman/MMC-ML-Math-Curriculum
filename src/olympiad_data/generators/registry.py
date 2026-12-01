#!/usr/bin/env python3
"""
Generator registry for the olympiad_data library.

This module provides the GeneratorRegistry class which implements a centralized
registration system for problem generators. It follows a singleton-like pattern
using class methods and class-level state, enabling decorator-based registration.

Design Features:
- Decorator-based registration: @GeneratorRegistry.register("name")
- Multi-index lookup: by name, stage, domain
- Lazy instantiation: Classes stored, instantiated on demand
- Thread-safe for registration (immutable after registration)
- Extensible: New generators auto-index on registration

Usage:
    >>> @GeneratorRegistry.register("my_addition")
    ... class MyAdditionGenerator(ProblemGenerator):
    ...     ...
    >>>
    >>> # Later:
    >>> gen = GeneratorRegistry.get("my_addition")
    >>> stage_1_gens = GeneratorRegistry.for_stage(1)
    >>> arithmetic_gens = GeneratorRegistry.for_domain(Domain.ARITHMETIC)
"""

from pathlib import Path
import re
from collections import defaultdict
from typing import (
    Callable,
    Dict,
    List,
    Optional,
    Set,
    Type,
    TypeVar,
    Union,
)

from .base import Domain, ProblemGenerator


# Type alias for stage identifiers (int or str like "2a")
StageID = Union[int, str]


# Type variable for the decorator
T = TypeVar("T", bound=ProblemGenerator)


class GeneratorRegistry:
    """
    Central registry for all problem generators.

    GeneratorRegistry maintains a mapping of generator names to classes,
    with secondary indices by stage and domain for efficient lookup.
    It uses class-level state for singleton-like behavior.

    Class Attributes:
        _generators: Main registry mapping names to generator classes.
        _by_stage: Index mapping stages to lists of generator names.
        _by_domain: Index mapping domains to lists of generator names.
        _instances: Cache of instantiated generators (optional reuse).

    Example:
        >>> # Registration via decorator
        >>> @GeneratorRegistry.register("addition_basic")
        ... class BasicAdditionGenerator(ProblemGenerator):
        ...     @property
        ...     def stage(self) -> int:
        ...         return 1
        ...
        ...     @property
        ...     def domain(self) -> Domain:
        ...         return Domain.ARITHMETIC
        ...     # ... rest of implementation
        >>>
        >>> # Lookup by name
        >>> gen = GeneratorRegistry.get("addition_basic")
        >>>
        >>> # Lookup by stage (returns all stage 1 generators)
        >>> stage_1_gens = GeneratorRegistry.for_stage(1)
        >>>
        >>> # Lookup by domain
        >>> arith_gens = GeneratorRegistry.for_domain(Domain.ARITHMETIC)
        >>>
        >>> # List all registered
        >>> all_names = GeneratorRegistry.list_all()
    """

    # Main registry: name -> generator class
    _generators: Dict[str, Type[ProblemGenerator]] = {}

    # Secondary indices for efficient lookup
    # _by_stage supports both int keys (e.g., 2) and str keys (e.g., "2a")
    _by_stage: Dict[StageID, List[str]] = defaultdict(list)
    _by_domain: Dict[Domain, List[str]] = defaultdict(list)

    # Optional instance cache for reuse (disabled by default)
    _instances: Dict[str, ProblemGenerator] = {}
    _cache_instances: bool = False

    @classmethod
    def register(
        cls,
        name: str,
        *,
        override: bool = False,
    ) -> Callable[[Type[T]], Type[T]]:
        """
        Decorator to register a generator class.

        This decorator registers a ProblemGenerator subclass with the registry,
        indexing it by name, stage, and domain for efficient lookup.

        Args:
            name: Unique identifier for this generator. Should be descriptive,
                  e.g., "addition_single_digit" or "quadratic_factoring".
            override: If True, allow overwriting existing registration.
                      Default False raises error on duplicate names.

        Returns:
            Callable: Decorator function that registers the class.

        Raises:
            ValueError: If name is already registered and override=False.
            TypeError: If decorated class is not a ProblemGenerator subclass.

        Example:
            >>> @GeneratorRegistry.register("my_generator")
            ... class MyGenerator(ProblemGenerator):
            ...     @property
            ...     def stage(self) -> int:
            ...         return 1
            ...     # ... rest of implementation

            >>> # With override for development
            >>> @GeneratorRegistry.register("my_generator", override=True)
            ... class MyImprovedGenerator(ProblemGenerator):
            ...     ...
        """
        def decorator(gen_cls: Type[T]) -> Type[T]:
            # Validate the class is a ProblemGenerator subclass
            if not issubclass(gen_cls, ProblemGenerator):
                raise TypeError(
                    f"Registered class must be a ProblemGenerator subclass, "
                    f"got {gen_cls.__name__}"
                )

            # Check for duplicate registration
            if name in cls._generators and not override:
                existing = cls._generators[name]
                raise ValueError(
                    f"Generator '{name}' is already registered to "
                    f"{existing.__name__}. Use override=True to replace."
                )

            # Register the class
            cls._generators[name] = gen_cls

            # Index by stage and domain
            # We need to instantiate temporarily to get property values
            # Use a sentinel instance pattern
            try:
                temp_instance = gen_cls()
                stage = temp_instance.stage
                domain = temp_instance.domain

                # Update stage index
                if name not in cls._by_stage[stage]:
                    cls._by_stage[stage].append(name)

                # Update domain index
                if name not in cls._by_domain[domain]:
                    cls._by_domain[domain].append(name)

            except Exception as e:
                # If instantiation fails, just register without indexing
                # This allows abstract intermediate classes to be decorated
                import warnings
                warnings.warn(
                    f"Could not index generator '{name}' by stage/domain: {e}. "
                    f"It will only be accessible by name.",
                    RuntimeWarning,
                )

            return gen_cls

        return decorator

    @classmethod
    def get(
        cls,
        name: str,
        *,
        cached: Optional[bool] = None,
    ) -> ProblemGenerator:
        """
        Instantiate and return a generator by name.

        Creates a new instance of the registered generator class.
        Optionally uses caching to return the same instance for
        repeated calls.

        Args:
            name: Registered name of the generator.
            cached: If True, return cached instance if available.
                    If False, always create new instance.
                    If None, use class-level _cache_instances setting.

        Returns:
            ProblemGenerator: An instance of the registered generator.

        Raises:
            KeyError: If no generator is registered with the given name.

        Example:
            >>> gen = GeneratorRegistry.get("addition_single_digit")
            >>> problem = gen.generate(difficulty=0.5)
        """
        if name not in cls._generators:
            available = ", ".join(sorted(cls._generators.keys()))
            raise KeyError(
                f"No generator registered with name '{name}'. "
                f"Available generators: {available or '(none)'}"
            )

        use_cache = cached if cached is not None else cls._cache_instances

        if use_cache and name in cls._instances:
            return cls._instances[name]

        gen_cls = cls._generators[name]
        instance = gen_cls()

        if use_cache:
            cls._instances[name] = instance

        return instance

    @classmethod
    def get_class(cls, name: str) -> Type[ProblemGenerator]:
        """
        Get the generator class (not instance) by name.

        Useful when you need to inspect the class or create
        multiple instances with different configurations.

        Args:
            name: Registered name of the generator.

        Returns:
            Type[ProblemGenerator]: The registered generator class.

        Raises:
            KeyError: If no generator is registered with the given name.
        """
        if name not in cls._generators:
            raise KeyError(f"No generator registered with name '{name}'")
        return cls._generators[name]

    @classmethod
    def source_file(cls, name: str) -> Optional[str]:
        """Absolute path of the module that DEFINES this generator, or None.

        Not `inspect.getfile`: 151 generators are built dynamically (spec-driven
        factories under `ABCMeta`), and for those `cls.__module__` is ``abc``, so
        `inspect.getfile` returns Python's own ``abc.py``. Walking the MRO to the
        first class whose module has a real ``__file__`` recovers the definition
        site.

        It lives here rather than at its caller because getting the walk wrong
        is SILENT -- `inspect.getfile` returns a plausible path (``abc.py``)
        instead of raising, so an open-coded version looks correct and
        misattributes 151 of ~1,270 generators. The first version of this walk
        was open-coded while attributing changed stages to changed files and
        reported 127 substages as unresolvable; the fix belongs next to the
        registry that creates the dynamic classes, not next to whoever notices.

        Current caller: `tests/generators/test_no_surviving_slot_markers.py`,
        which uses it to tell a shipped generator from a fixture that a test
        module registered into this global registry at import time.
        """
        import sys as _sys

        target = cls._generators.get(name)
        if target is None:
            return None
        for klass in getattr(target, "__mro__", (target,)):
            module = _sys.modules.get(getattr(klass, "__module__", ""))
            path = getattr(module, "__file__", None)
            if path and not path.endswith(("abc.py", "typing.py")):
                return str(Path(path).resolve())
        return None

    @classmethod
    def _parse_substage(cls, stage: StageID) -> Optional[int]:
        """
        Extract parent stage number from a sub-stage string.

        Args:
            stage: Stage identifier (int or str like "2a").

        Returns:
            Optional[int]: Parent stage number if stage is a sub-stage string,
                           None otherwise.

        Example:
            >>> cls._parse_substage("2a")
            2
            >>> cls._parse_substage(2)
            None
            >>> cls._parse_substage("3b")
            3
        """
        if isinstance(stage, str):
            match = re.match(r'^(\d+)[a-zA-Z]$', stage)
            if match:
                return int(match.group(1))
        return None

    @classmethod
    def for_stage(
        cls,
        stage: StageID,
        *,
        instantiate: bool = True,
    ) -> List[ProblemGenerator]:
        """
        Get all generators for a curriculum stage.

        Returns generators that are designed for the specified
        curriculum stage. Supports both integer stages and sub-stage
        strings (e.g., "2a").

        For sub-stages like "2a":
        - Returns generators specifically registered for "2a"
        - Parent stage fallback is ONLY included if the sub-stage does NOT
          have `allowed_operations` constraints. Sub-stages with operation
          constraints (like "2a" = addition only) should not mix with parent
          stage generators that include other operations.

        Args:
            stage: Curriculum stage number or sub-stage string ("2a").
            instantiate: If True (default), return instances.
                         If False, return list of names.

        Returns:
            List[ProblemGenerator]: Instantiated generators for the stage,
            or List[str] if instantiate=False.

        Example:
            >>> # Get all stage 1 generators
            >>> gens = GeneratorRegistry.for_stage(1)
            >>> for gen in gens:
            ...     problem = gen.generate()
            ...     print(problem.problem_type)
            >>>
            >>> # Get generators for sub-stage "2a" (addition only)
            >>> # Returns ONLY "2a"-specific generators (no parent fallback)
            >>> gens_2a = GeneratorRegistry.for_stage("2a")
        """
        # Generators are now indexed by NUMERIC IDs (e.g., "2.22")
        # Convert letter IDs to numeric for lookup; numeric IDs used as-is
        lookup_stage = stage  # For registry lookup (generators use numeric format)
        config_stage = stage  # For config lookup (configs use numeric format)

        try:
            from olympiad_data.curriculum.stages import LEGACY_STAGE_MAP

            if isinstance(stage, str) and '.' in stage:
                # Numeric ID like "2.22" -> use as-is for both lookup and config
                lookup_stage = stage
                config_stage = stage
            elif isinstance(stage, str) and '.' not in stage and not stage.isdigit():
                # Letter ID like "2v" -> convert to numeric for lookup
                lookup_stage = LEGACY_STAGE_MAP.get(stage, stage)
                config_stage = LEGACY_STAGE_MAP.get(stage, stage)
        except ImportError:
            # If stages module not available, use stage as-is
            pass

        # Get generators registered for this exact stage
        names = list(cls._by_stage.get(lookup_stage, []))

        # If this is an integer stage, also include all substage generators
        # e.g., stage 2 includes 2a, 2b, 2c, 2d, 2e generators
        if isinstance(stage, int):
            # Look for substage keys like "2a", "2b", etc.
            for key in cls._by_stage.keys():
                if isinstance(key, str):
                    parent = cls._parse_substage(key)
                    if parent == stage:
                        # This is a substage of our stage
                        for name in cls._by_stage[key]:
                            if name not in names:
                                names.append(name)

        # If this is a sub-stage string, check if we should include parent fallback
        parent_stage = cls._parse_substage(lookup_stage)
        if parent_stage is not None:
            # Check if this sub-stage has allowed_operations constraints
            # If it does, we should NOT include parent stage fallback UNLESS
            # no generators are registered for this specific substage
            should_include_parent = True
            allowed_ops = None
            config = None  # Initialize to avoid UnboundLocalError
            try:
                from olympiad_data.curriculum.stages import (
                    is_substage,
                    get_stage_config,
                    ArithmeticOp,
                )
                if is_substage(config_stage):
                    config = get_stage_config(config_stage)
                    # SubStageConfig has allowed_operations attribute
                    if hasattr(config, 'allowed_operations') and config.allowed_operations is not None:
                        allowed_ops = config.allowed_operations
                        # Only skip parent fallback if we have substage-specific generators
                        if names:
                            should_include_parent = False
                        # If no substage-specific generators, we MUST fall back to parent
            except ImportError:
                # If stages module not available, use parent fallback as before
                pass

            if should_include_parent:
                parent_names = cls._by_stage.get(parent_stage, [])
                # Add parent generators that aren't already in the list
                # Filter by domain to avoid mixing arithmetic with fraction generators
                # If we have operation constraints, also filter by matching problem_types
                substage_domain = None
                try:
                    substage_domain = config.allowed_domains if config else None
                except Exception:
                    pass

                # PEMDAS operation types - these should NOT be mixed with basic arithmetic
                # Stages 2f-2i have allowed_operations=None meaning "all basic ops"
                # but should NOT include PEMDAS generators (add_multiply, multiply_add, etc.)
                PEMDAS_PROBLEM_TYPES = {
                    'add_multiply', 'multiply_add', 'parentheses',
                    'three_operations', 'mixed_all'
                }

                # BASIC ARITHMETIC operation identifiers used in substage names
                BASIC_OPS = {'add', 'sub', 'mul', 'div', 'mod'}

                # For substages with allowed_operations=None (all basic ops),
                # also include sibling substage generators that have basic operations
                # BUT only from single-operation substages (like 2a-2e), not from
                # specialized substages like 2j-2k (multi-digit) or 2l-2o (PEMDAS)
                if allowed_ops is None:
                    # Get max_digits for current stage to filter appropriately
                    current_max_digits = getattr(config, 'max_digits', None)

                    # Look for sibling substage generators with basic arithmetic
                    for key in cls._by_stage.keys():
                        if isinstance(key, str):
                            sibling_parent = cls._parse_substage(key)
                            if sibling_parent == parent_stage and key != lookup_stage:
                                # This is a sibling substage
                                # Check if it has its own allowed_operations constraint
                                # If it does, it's a specialized substage - skip it
                                # unless it's a basic single-op substage (add, sub, mul, div, mod)
                                try:
                                    # Convert key to numeric format if needed
                                    sibling_config_key = key
                                    if '.' not in key:
                                        # Letter format, convert to numeric
                                        sibling_config_key = LEGACY_STAGE_MAP.get(key, key)
                                    sibling_config = get_stage_config(sibling_config_key)
                                    sibling_ops = getattr(sibling_config, 'allowed_operations', None)
                                    sibling_max_digits = getattr(sibling_config, 'max_digits', None)

                                    # Skip substages that have specialized operations
                                    # (like multidigit_multiplication, multidigit_division, or PEMDAS)
                                    if sibling_ops is not None:
                                        # Check if it's a basic single-op substage (add, sub, mul, div, mod)
                                        # These are the only ones we want to include
                                        is_basic_single_op = sibling_ops <= ArithmeticOp.ALL
                                        if not is_basic_single_op:
                                            # This is a specialized substage (multidigit, PEMDAS, etc.)
                                            continue

                                    # Also check max_digits compatibility
                                    if current_max_digits is not None and sibling_max_digits is not None:
                                        if sibling_max_digits > current_max_digits:
                                            continue  # Skip higher digit substages

                                except Exception:
                                    pass

                                for sibling_name in cls._by_stage[key]:
                                    if sibling_name not in names:
                                        # Check if this is a basic arithmetic generator
                                        sibling_gen = cls.get(sibling_name)
                                        sibling_pts = getattr(sibling_gen, 'problem_types', [])
                                        # Include if it has basic ops (not PEMDAS)
                                        is_basic = any(
                                            any(op in pt.lower() for op in BASIC_OPS)
                                            for pt in sibling_pts
                                        )
                                        is_pemdas = any(
                                            pt.lower() in PEMDAS_PROBLEM_TYPES
                                            for pt in sibling_pts
                                        )
                                        if is_basic and not is_pemdas:
                                            names.append(sibling_name)

                for name in parent_names:
                    if name not in names:
                        gen_class = cls._generators.get(name)
                        if gen_class:
                            try:
                                instance = cls.get(name)

                                # Always check domain match if we have domain constraints
                                if substage_domain is not None:
                                    gen_domain = getattr(instance, 'domain', None)
                                    if gen_domain is not None and gen_domain not in substage_domain:
                                        continue  # Skip - wrong domain

                                # If we have operation constraints, check problem_types match
                                if allowed_ops is not None:
                                    problem_types = getattr(instance, 'problem_types', [])
                                    # Check if any problem_type contains an allowed operation name
                                    op_names = {op.lower() for op in allowed_ops}
                                    matches = any(
                                        any(op in pt.lower() for op in op_names)
                                        for pt in problem_types
                                    )
                                    if not matches:
                                        continue  # Skip - operation doesn't match
                                else:
                                    # allowed_ops is None means "all basic arithmetic ops"
                                    # We should EXCLUDE generators that have PEMDAS problem types
                                    # because PEMDAS has its own dedicated substages (2j-2m)
                                    problem_types = getattr(instance, 'problem_types', [])
                                    is_pemdas_generator = any(
                                        pt.lower() in PEMDAS_PROBLEM_TYPES
                                        for pt in problem_types
                                    )
                                    if is_pemdas_generator:
                                        continue  # Skip - this is a PEMDAS generator

                                names.append(name)
                            except Exception:
                                # If we can't check, include it anyway
                                names.append(name)
                        else:
                            names.append(name)

        if not instantiate:
            return names

        return [cls.get(name) for name in names]

    @classmethod
    def for_domain(
        cls,
        domain: Domain,
        *,
        instantiate: bool = True,
    ) -> List[ProblemGenerator]:
        """
        Get all generators for a mathematical domain.

        Returns generators that produce problems in the specified
        mathematical domain.

        Args:
            domain: Domain enum value (e.g., Domain.ARITHMETIC).
            instantiate: If True (default), return instances.
                         If False, return list of names.

        Returns:
            List[ProblemGenerator]: Instantiated generators for the domain,
            or List[str] if instantiate=False.

        Example:
            >>> # Get all arithmetic generators
            >>> gens = GeneratorRegistry.for_domain(Domain.ARITHMETIC)
            >>> for gen in gens:
            ...     print(gen.stage, gen.problem_types)
        """
        names = cls._by_domain.get(domain, [])

        if not instantiate:
            return list(names)

        return [cls.get(name) for name in names]

    @classmethod
    def for_stage_and_domain(
        cls,
        stage: StageID,
        domain: Domain,
        *,
        instantiate: bool = True,
    ) -> List[ProblemGenerator]:
        """
        Get generators matching both stage and domain criteria.

        Intersection of for_stage() and for_domain() results.
        Supports sub-stage fallback (e.g., "2a" falls back to stage 2).

        Args:
            stage: Curriculum stage number or sub-stage string.
            domain: Domain enum value.
            instantiate: If True, return instances; if False, return names.

        Returns:
            List: Matching generators or names.
        """
        # Use for_stage to get names with sub-stage fallback support
        stage_names = set(cls.for_stage(stage, instantiate=False))
        domain_names = set(cls._by_domain.get(domain, []))
        names = list(stage_names & domain_names)

        if not instantiate:
            return names

        return [cls.get(name) for name in names]

    @classmethod
    def for_substage(
        cls,
        substage: str,
        *,
        instantiate: bool = True,
    ) -> List[ProblemGenerator]:
        """
        Get generators for a specific sub-stage like '2a'.

        This is a convenience method that calls for_stage() with a
        string sub-stage identifier.

        For sub-stages with `allowed_operations` constraints (e.g., "2a" is
        addition-only), ONLY sub-stage-specific generators are returned.
        Parent stage fallback is skipped to avoid mixing operations.

        For sub-stages without operation constraints (e.g., "2f" allows all
        operations), parent stage generators are included as fallback.

        Args:
            substage: Sub-stage string like "2a", "3b", "4c".
            instantiate: If True (default), return instances.
                         If False, return list of names.

        Returns:
            List[ProblemGenerator]: Instantiated generators for the sub-stage,
            or List[str] if instantiate=False.

        Raises:
            ValueError: If substage is not a valid sub-stage string format.

        Example:
            >>> # Get generators for sub-stage "2a" (addition only)
            >>> # Returns ONLY addition generators, no parent fallback
            >>> gens = GeneratorRegistry.for_substage("2a")
            >>> names = GeneratorRegistry.for_substage("2a", instantiate=False)
        """
        if not isinstance(substage, str) or not re.match(r'^\d+[a-zA-Z]$', substage):
            raise ValueError(
                f"Invalid sub-stage format '{substage}'. "
                f"Expected format like '2a', '3b', '4c'."
            )
        return cls.for_stage(substage, instantiate=instantiate)

    @classmethod
    def get_stages_for_generator(cls, name: str) -> List[StageID]:
        """
        Get all stages/sub-stages a generator is registered for.

        Searches all stage indices to find which stages include
        the specified generator.

        Args:
            name: Registered generator name.

        Returns:
            List[StageID]: All stages (int or str) where this generator
                           is registered. Empty list if not found.

        Raises:
            KeyError: If no generator is registered with the given name.

        Example:
            >>> # If "arithmetic_mixed" is registered for stage 2
            >>> # and "addition_basic" is registered for "2a"
            >>> GeneratorRegistry.get_stages_for_generator("arithmetic_mixed")
            [2]
            >>> GeneratorRegistry.get_stages_for_generator("addition_basic")
            ["2a"]
        """
        if name not in cls._generators:
            raise KeyError(f"No generator registered with name '{name}'")

        stages: List[StageID] = []
        for stage_id, names in cls._by_stage.items():
            if name in names:
                stages.append(stage_id)

        # Sort: ints first, then strings
        int_stages = sorted([s for s in stages if isinstance(s, int)])
        str_stages = sorted([s for s in stages if isinstance(s, str)])
        return int_stages + str_stages

    @classmethod
    def list_all(cls) -> List[str]:
        """
        List all registered generator names.

        Returns:
            List[str]: Sorted list of all registered generator names.

        Example:
            >>> names = GeneratorRegistry.list_all()
            >>> print(names)
            ['addition_single_digit', 'subtraction_single_digit', ...]
        """
        return sorted(cls._generators.keys())

    @classmethod
    def list_stages(cls) -> List[StageID]:
        """
        List all stages that have registered generators.

        Returns:
            List[StageID]: Sorted list of stage numbers/sub-stages with generators.
                           Integer stages are sorted first, then string sub-stages.
        """
        # Separate int and str keys for proper sorting
        int_stages = [k for k in cls._by_stage.keys() if isinstance(k, int)]
        str_stages = [k for k in cls._by_stage.keys() if isinstance(k, str)]
        return sorted(int_stages) + sorted(str_stages)

    @classmethod
    def list_domains(cls) -> List[Domain]:
        """
        List all domains that have registered generators.

        Returns:
            List[Domain]: List of domains with generators.
        """
        return list(cls._by_domain.keys())

    @classmethod
    def info(cls, name: str) -> Dict:
        """
        Get detailed information about a registered generator.

        Args:
            name: Registered generator name.

        Returns:
            Dict: Information including class name, stage, domain, problem_types.
        """
        if name not in cls._generators:
            raise KeyError(f"No generator registered with name '{name}'")

        gen_cls = cls._generators[name]
        instance = cls.get(name, cached=True)

        return {
            "name": name,
            "class": gen_cls.__name__,
            "module": gen_cls.__module__,
            "stage": instance.stage,
            "domain": instance.domain,
            "problem_types": instance.problem_types,
            "docstring": gen_cls.__doc__,
        }

    @classmethod
    def clear(cls) -> None:
        """
        Clear all registrations.

        WARNING: This is primarily for testing. Use with caution
        in production code as it will remove all registered generators.
        """
        cls._generators.clear()
        cls._by_stage.clear()
        cls._by_domain.clear()
        cls._instances.clear()

    @classmethod
    def unregister(cls, name: str) -> bool:
        """
        Remove a generator from the registry.

        Args:
            name: Name of the generator to remove.

        Returns:
            bool: True if generator was removed, False if not found.
        """
        if name not in cls._generators:
            return False

        # Get info before removal for index cleanup
        try:
            instance = cls.get(name, cached=True)
            stage = instance.stage
            domain = instance.domain

            # Clean up indices
            if stage in cls._by_stage and name in cls._by_stage[stage]:
                cls._by_stage[stage].remove(name)
            if domain in cls._by_domain and name in cls._by_domain[domain]:
                cls._by_domain[domain].remove(name)

        except Exception:
            # Index cleanup failed, proceed with removal anyway
            pass

        # Remove from main registry and cache
        del cls._generators[name]
        cls._instances.pop(name, None)

        return True

    @classmethod
    def enable_caching(cls) -> None:
        """Enable instance caching for repeated get() calls."""
        cls._cache_instances = True

    @classmethod
    def disable_caching(cls) -> None:
        """Disable instance caching and clear existing cache."""
        cls._cache_instances = False
        cls._instances.clear()


# Convenience function for the register decorator
def register(name: str, *, override: bool = False) -> Callable[[Type[T]], Type[T]]:
    """
    Convenience decorator for generator registration.

    This is a module-level alias for GeneratorRegistry.register().

    Args:
        name: Unique identifier for the generator.
        override: Allow overwriting existing registration.

    Returns:
        Decorator function.

    Example:
        >>> from olympiad_data.generators import register
        >>>
        >>> @register("my_generator")
        ... class MyGenerator(ProblemGenerator):
        ...     ...
    """
    return GeneratorRegistry.register(name, override=override)


__all__ = [
    "GeneratorRegistry",
    "register",
    "StageID",
]
