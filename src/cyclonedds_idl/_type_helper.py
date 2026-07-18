"""
 * Copyright(c) 2021 to 2022 ZettaScale Technology and others
 *
 * This program and the accompanying materials are made available under the
 * terms of the Eclipse Public License v. 2.0 which is available at
 * http://www.eclipse.org/legal/epl-2.0, or the Eclipse Distribution License
 * v. 1.0 which is available at
 * http://www.eclipse.org/org/documents/edl-v10.php.
 *
 * SPDX-License-Identifier: EPL-2.0 OR BSD-3-Clause
"""

import sys


if sys.version_info < (3, 9):
    raise NotImplementedError("This package cannot be used in Python version 3.8 or lower.")
else:
    # We are in any Python 3.9 or 3.10 (maybe higher?) version
    from typing import Annotated, get_origin, get_args, get_type_hints  # noqa F401


if sys.version_info >= (3, 14):
    import annotationlib

    def get_class_annotations(cls):
        """Return class annotations without failing on unresolved forward refs."""
        return annotationlib.get_annotations(
            cls, format=annotationlib.Format.FORWARDREF
        )

    def merge_inherited_annotations(cls, bases):
        """Preserve the IDL metaclass' historical inherited-annotation behavior."""
        own_annotate = cls.__annotate__

        if own_annotate is None:
            inherited = {}
            for base in bases:
                inherited.update(get_class_annotations(base))
            if inherited:
                inherited.update(cls.__dict__.get("__annotations__", {}))
                cls.__annotations__ = inherited
            return

        def annotate_with_bases(format):
            annotations = {}
            for base in bases:
                annotations.update(annotationlib.get_annotations(base, format=format))
            annotations.update(
                annotationlib.call_annotate_function(
                    own_annotate, format, owner=cls
                )
            )
            return annotations

        cls.__annotate__ = annotate_with_bases
else:
    def get_class_annotations(cls):
        return cls.__annotations__

    def merge_inherited_annotations(cls, bases):
        return None


__all__ = [
    "Annotated", "get_origin", "get_args", "get_type_hints",
    "get_class_annotations", "merge_inherited_annotations"
]
