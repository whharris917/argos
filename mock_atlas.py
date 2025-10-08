import json
import sys
from pathlib import Path


def scan_directory(directory_path):
    """
    Recursively scan a directory and build a tree structure.
    """
    path = Path(directory_path)
    
    if not path.is_dir():
        return None
    
    node = {
        "name": path.name,
        "type": "directory",
        "path": str(path),
        "children": []
    }
    
    # Get all items in directory, sorted (directories first, then files)
    items = sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
    
    for item in items:
        # Skip hidden files and __pycache__
        if item.name.startswith('.') or item.name == '__pycache__':
            continue
            
        if item.is_dir():
            # Recursively scan subdirectories
            child_node = scan_directory(item)
            if child_node:
                node["children"].append(child_node)
        else:
            # Add file
            node["children"].append({
                "name": item.name,
                "type": "file",
                "path": str(item)
            })
    
    return node


def generate_file_list(node, base_path, file_list=None):
    """
    Generate a flat list of all files with relative paths.
    """
    if file_list is None:
        file_list = []
    
    if node["type"] == "file":
        rel_path = Path(node["path"]).relative_to(base_path)
        file_list.append({
            "path": str(rel_path).replace('\\', '/'),
            "full_path": node["path"],
            "type": "module"
        })
    elif node["type"] == "directory":
        for child in node.get("children", []):
            generate_file_list(child, base_path, file_list)
    
    return file_list


def generate_code_structure(project_root):
    """
    Hard-coded code structure for the sample_project.
    This represents what would be extracted via AST parsing.
    """
    return {
        "packages": [
            {
                "name": "models",
                "path": "models/",
                "modules": [
                    {
                        "name": "__init__",
                        "file": "models/__init__.py",
                        "classes": [],
                        "functions": []
                    },
                    {
                        "name": "user",
                        "file": "models/user.py",
                        "classes": [
                            {
                                "name": "User",
                                "line_start": 9,
                                "methods": [
                                    "__init__",
                                    "add_to_cart",
                                    "remove_from_cart",
                                    "get_cart_total",
                                    "checkout",
                                    "get_order_history"
                                ],
                                "inherits_from": []
                            },
                            {
                                "name": "Admin",
                                "line_start": 44,
                                "methods": [
                                    "__init__",
                                    "view_all_orders",
                                    "ban_user"
                                ],
                                "inherits_from": ["User"]
                            }
                        ],
                        "functions": []
                    },
                    {
                        "name": "product",
                        "file": "models/product.py",
                        "classes": [
                            {
                                "name": "Product",
                                "line_start": 7,
                                "methods": [
                                    "__init__",
                                    "update_stock",
                                    "is_available",
                                    "apply_discount",
                                    "__str__"
                                ],
                                "inherits_from": []
                            },
                            {
                                "name": "DigitalProduct",
                                "line_start": 33,
                                "methods": [
                                    "__init__",
                                    "get_download_link",
                                    "is_available"
                                ],
                                "inherits_from": ["Product"]
                            },
                            {
                                "name": "PhysicalProduct",
                                "line_start": 48,
                                "methods": [
                                    "__init__",
                                    "calculate_shipping_cost"
                                ],
                                "inherits_from": ["Product"]
                            }
                        ],
                        "functions": []
                    },
                    {
                        "name": "order",
                        "file": "models/order.py",
                        "classes": [
                            {
                                "name": "OrderStatus",
                                "line_start": 12,
                                "methods": [],
                                "inherits_from": ["Enum"],
                                "type": "enum"
                            },
                            {
                                "name": "Order",
                                "line_start": 21,
                                "methods": [
                                    "__init__",
                                    "update_status",
                                    "cancel",
                                    "get_summary"
                                ],
                                "inherits_from": []
                            }
                        ],
                        "functions": []
                    }
                ]
            },
            {
                "name": "utils",
                "path": "utils/",
                "modules": [
                    {
                        "name": "__init__",
                        "file": "utils/__init__.py",
                        "classes": [],
                        "functions": []
                    },
                    {
                        "name": "database",
                        "file": "utils/database.py",
                        "classes": [
                            {
                                "name": "Database",
                                "line_start": 9,
                                "methods": [
                                    "__init__",
                                    "_get_connection",
                                    "_initialize_tables",
                                    "save",
                                    "query",
                                    "execute"
                                ],
                                "inherits_from": []
                            }
                        ],
                        "functions": []
                    },
                    {
                        "name": "logger",
                        "file": "utils/logger.py",
                        "classes": [
                            {
                                "name": "Logger",
                                "line_start": 8,
                                "methods": [
                                    "__init__",
                                    "debug",
                                    "info",
                                    "warning",
                                    "error",
                                    "critical"
                                ],
                                "inherits_from": []
                            }
                        ],
                        "functions": [
                            {
                                "name": "format_timestamp",
                                "line_start": 47
                            }
                        ]
                    },
                    {
                        "name": "validators",
                        "file": "utils/validators.py",
                        "classes": [
                            {
                                "name": "ValidationError",
                                "line_start": 35,
                                "methods": [],
                                "inherits_from": ["Exception"]
                            }
                        ],
                        "functions": [
                            {
                                "name": "validate_email",
                                "line_start": 7
                            },
                            {
                                "name": "validate_price",
                                "line_start": 13
                            },
                            {
                                "name": "validate_stock",
                                "line_start": 18
                            },
                            {
                                "name": "sanitize_string",
                                "line_start": 23
                            }
                        ]
                    }
                ]
            }
        ],
        "root_module": {
            "name": "main",
            "file": "main.py",
            "classes": [],
            "functions": [
                {
                    "name": "main",
                    "line_start": 10
                }
            ]
        }
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python mock_atlas.py <project_directory>", file=sys.stderr)
        sys.exit(1)
    
    project_root = Path(sys.argv[1]).resolve()
    
    if not project_root.exists():
        print(f"Error: Directory {project_root} does not exist", file=sys.stderr)
        sys.exit(1)
    
    # Scan the directory structure
    structure = scan_directory(project_root)
    
    # Generate file list
    files = generate_file_list(structure, project_root)
    
    # Generate code structure (hard-coded for sample_project)
    code_structure = generate_code_structure(project_root)
    
    atlas_data = {
        "project_root": str(project_root),
        "files": files,
        "structure": structure,
        "code_structure": code_structure
    }
    
    # Write to stdout so Electron can read it
    print(json.dumps(atlas_data, indent=2))