"""
Model Registry for Olympiad-AI.

Provides a centralized registration and instantiation system for model
architectures. New architectures can be added by decorating a factory
function with @ModelRegistry.register("name").

Example:
    >>> from models import ModelRegistry
    >>>
    >>> # Register a new model
    >>> @ModelRegistry.register("my_model")
    >>> def create_my_model(vocab_size: int, **kwargs):
    ...     return MyModel(vocab_size=vocab_size, **kwargs)
    >>>
    >>> # List available models
    >>> print(ModelRegistry.list_models())
    ['morph_seed', 'my_model']
    >>>
    >>> # Create a model by name
    >>> model = ModelRegistry.create("morph_seed", vocab_size=50000, d_model=512)
"""

from typing import Dict, Callable, Any, List


class ModelRegistry:
    """
    Registry for model architectures.

    Attributes:
        _models: Dictionary mapping model names to factory functions

    Class Methods:
        register: Decorator to register a model factory
        create: Create a model by name
        list_models: List available model names
        get_factory: Get factory function for a model name
    """

    _models: Dict[str, Callable[..., Any]] = {}

    @classmethod
    def register(cls, name: str):
        """
        Decorator to register a model factory.

        The factory function should accept keyword arguments and return
        a model instance conforming to the OlympiadModel protocol.

        Args:
            name: Unique identifier for the model architecture

        Returns:
            Decorator function that registers the factory

        Example:
            >>> @ModelRegistry.register("my_transformer")
            >>> def create_my_transformer(vocab_size: int, d_model: int = 512):
            ...     return MyTransformer(vocab_size, d_model)
        """
        def decorator(factory_fn: Callable[..., Any]) -> Callable[..., Any]:
            if name in cls._models:
                import warnings
                warnings.warn(
                    f"Model '{name}' is already registered. "
                    f"Overwriting with new factory.",
                    UserWarning
                )
            cls._models[name] = factory_fn
            return factory_fn
        return decorator

    @classmethod
    def create(cls, name: str, **kwargs) -> Any:
        """
        Create a model by name.

        Args:
            name: Model architecture name (must be registered)
            **kwargs: Arguments passed to the factory function

        Returns:
            Model instance

        Raises:
            ValueError: If model name is not registered

        Example:
            >>> model = ModelRegistry.create(
            ...     "morph_seed",
            ...     vocab_size=50000,
            ...     d_model=768,
            ...     n_heads=12,
            ...     n_layers=12,
            ...     device="cuda",
            ... )
        """
        if name not in cls._models:
            available = list(cls._models.keys())
            raise ValueError(
                f"Unknown model '{name}'. Available models: {available}"
            )
        return cls._models[name](**kwargs)

    @classmethod
    def list_models(cls) -> List[str]:
        """
        List available model architecture names.

        Returns:
            List of registered model names

        Example:
            >>> print(ModelRegistry.list_models())
            ['morph_seed']
        """
        return list(cls._models.keys())

    @classmethod
    def get_factory(cls, name: str) -> Callable[..., Any]:
        """
        Get factory function for a model name.

        Useful for inspecting the factory signature or calling with
        custom preprocessing.

        Args:
            name: Model architecture name

        Returns:
            Factory function

        Raises:
            ValueError: If model name is not registered
        """
        if name not in cls._models:
            available = list(cls._models.keys())
            raise ValueError(
                f"Unknown model '{name}'. Available models: {available}"
            )
        return cls._models[name]
