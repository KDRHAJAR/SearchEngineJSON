import os

import tempfile

def create_temp_file(size_mb):
    """Crée un fichier temporaire de la taille demandée (en Mo), avec du vrai contenu non compressible."""
    size_bytes = int(size_mb * 1024 * 1024)
    fd, path = tempfile.mkstemp(suffix=".dat")
    with os.fdopen(fd, 'wb') as tmp:
        block_size = 1024  # 1 Ko
        full_blocks = size_bytes // block_size
        remaining_bytes = size_bytes % block_size

        block = b'A' * block_size
        for _ in range(full_blocks):
            tmp.write(block)

        if remaining_bytes:
            tmp.write(b'B' * remaining_bytes)

    return path