from fastapi import params

from api.routers import require_caller

dependencies: tuple[params.Depends, ...] = (params.Depends(require_caller),)
