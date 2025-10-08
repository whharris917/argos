// State
let currentProject = null;
let atlasData = null;
let openFiles = new Map(); // filepath -> content
let activeFile = null;
let explorerMode = 'file'; // 'file' or 'code'

// DOM Elements
const openProjectBtn = document.getElementById('openProjectBtn');
const saveFileBtn = document.getElementById('saveFileBtn');
const projectPathSpan = document.getElementById('projectPath');
const fileTree = document.getElementById('fileTree');
const codeTree = document.getElementById('codeTree');
const explorerTitle = document.getElementById('explorerTitle');
const toggleExplorerBtn = document.getElementById('toggleExplorerBtn');
const editorTabs = document.getElementById('editorTabs');
const codeEditor = document.getElementById('codeEditor');
const welcomeScreen = document.getElementById('welcomeScreen');
const statusText = document.getElementById('statusText');

// Event Listeners
openProjectBtn.addEventListener('click', openProject);
saveFileBtn.addEventListener('click', saveCurrentFile);
toggleExplorerBtn.addEventListener('click', toggleExplorer);
codeEditor.addEventListener('input', () => {
  if (activeFile) {
    openFiles.set(activeFile, codeEditor.value);
    markTabAsModified(activeFile);
  }
});

async function openProject() {
  try {
    const projectPath = await window.electronAPI.openDirectory();
    if (!projectPath) return;

    updateStatus('Analyzing project...');
    currentProject = projectPath;
    projectPathSpan.textContent = projectPath;

    // Run Atlas analyzer
    atlasData = await window.electronAPI.analyzeProject(projectPath);
    
    // Render file tree
    renderFileTree(atlasData.structure);
    updateStatus('Project loaded');
    
    // Enable toggle button
    toggleExplorerBtn.disabled = false;
  } catch (err) {
    updateStatus('Error: ' + err.message);
    console.error(err);
  }
}

function toggleExplorer() {
  if (explorerMode === 'file') {
    // Switch to Code Explorer
    explorerMode = 'code';
    explorerTitle.textContent = 'Code Explorer';
    fileTree.classList.add('hidden');
    codeTree.classList.remove('hidden');
    renderCodeTree();
  } else {
    // Switch to File Explorer
    explorerMode = 'file';
    explorerTitle.textContent = 'File Explorer';
    fileTree.classList.remove('hidden');
    codeTree.classList.add('hidden');
  }
}

function renderFileTree(structure) {
  fileTree.innerHTML = '';
  // Start rendering children of the root (skip the root project folder itself)
  if (structure.children) {
    structure.children.forEach(child => {
      renderTreeNode(child, fileTree, 0);
    });
  }
}

function renderTreeNode(node, parentElement, depth) {
  if (node.type === 'directory') {
    // Create wrapper for directory and its children
    const wrapper = document.createElement('div');
    
    // Directory item
    const item = document.createElement('div');
    item.className = 'tree-item directory';
    item.style.paddingLeft = (depth * 16 + 8) + 'px';
    
    const hasChildren = node.children && node.children.length > 0;
    
    // Create expand icon span
    const expandSpan = document.createElement('span');
    expandSpan.className = 'tree-expand';
    if (hasChildren) {
      expandSpan.textContent = '▶';
    }
    
    // Create icon span
    const iconSpan = document.createElement('span');
    iconSpan.className = 'tree-icon';
    iconSpan.textContent = '📁';
    
    // Create name text
    const nameText = document.createTextNode(node.name);
    
    // Assemble the item
    item.appendChild(expandSpan);
    item.appendChild(iconSpan);
    item.appendChild(nameText);
    
    // Toggle expand/collapse on click anywhere on the item
    if (hasChildren) {
      item.addEventListener('click', (e) => {
        e.stopPropagation();
        const childrenDiv = wrapper.querySelector('.tree-children');
        if (childrenDiv.classList.contains('expanded')) {
          childrenDiv.classList.remove('expanded');
          expandSpan.textContent = '▶';
        } else {
          childrenDiv.classList.add('expanded');
          expandSpan.textContent = '▼';
        }
      });
    }
    
    wrapper.appendChild(item);
    
    // Create children container
    if (hasChildren) {
      const childrenDiv = document.createElement('div');
      childrenDiv.className = 'tree-children'; // Start collapsed
      
      node.children.forEach(child => {
        renderTreeNode(child, childrenDiv, depth + 1);
      });
      
      wrapper.appendChild(childrenDiv);
    }
    
    parentElement.appendChild(wrapper);
  } else {
    // File item
    const item = document.createElement('div');
    item.className = 'tree-item file';
    item.style.paddingLeft = (depth * 16 + 8) + 'px';
    
    // Create expand placeholder
    const expandSpan = document.createElement('span');
    expandSpan.className = 'tree-expand';
    
    // Create icon span
    const iconSpan = document.createElement('span');
    iconSpan.className = 'tree-icon';
    iconSpan.textContent = '📄';
    
    // Create name text
    const nameText = document.createTextNode(node.name);
    
    // Assemble
    item.appendChild(expandSpan);
    item.appendChild(iconSpan);
    item.appendChild(nameText);
    
    // Add click handler to open file
    item.addEventListener('click', () => {
      const relativePath = getRelativePath(node.path);
      openFile(relativePath);
      
      // Update selection
      document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('selected'));
      item.classList.add('selected');
    });
    
    parentElement.appendChild(item);
  }
}

function getRelativePath(fullPath) {
  // Convert absolute path to relative path from project root
  if (fullPath.startsWith(currentProject)) {
    return fullPath.substring(currentProject.length + 1).replace(/\\/g, '/');
  }
  return fullPath;
}

async function openFile(relativePath) {
  try {
    // Build full path from current project + relative path
    const fullPath = `${currentProject}${Path.sep}${relativePath}`.replace(/\//g, Path.sep);
    
    // Check if already open
    if (openFiles.has(fullPath)) {
      switchToFile(fullPath);
      return;
    }

    updateStatus('Loading file...');
    const content = await window.electronAPI.readFile(fullPath);
    
    openFiles.set(fullPath, content);
    activeFile = fullPath;
    
    // Show editor
    welcomeScreen.style.display = 'none';
    codeEditor.classList.remove('hidden');
    codeEditor.value = content;
    saveFileBtn.disabled = false;
    
    // Add tab
    renderTabs();
    updateStatus(`Opened: ${relativePath}`);
  } catch (err) {
    updateStatus('Error opening file: ' + err.message);
    console.error(err);
  }
}

// Helper to get platform-specific path separator
const Path = {
  sep: navigator.platform.indexOf('Win') > -1 ? '\\' : '/'
};

function switchToFile(fullPath) {
  activeFile = fullPath;
  codeEditor.value = openFiles.get(fullPath);
  renderTabs();
}

function renderTabs() {
  editorTabs.innerHTML = '';
  
  openFiles.forEach((content, filePath) => {
    const tab = document.createElement('div');
    tab.className = 'editor-tab';
    if (filePath === activeFile) {
      tab.classList.add('active');
    }
    
    const fileName = filePath.split(/[/\\]/).pop();
    tab.innerHTML = `
      <span>${fileName}</span>
      <span class="tab-close">✕</span>
    `;
    
    tab.addEventListener('click', (e) => {
      if (e.target.classList.contains('tab-close')) {
        closeFile(filePath);
      } else {
        switchToFile(filePath);
      }
    });
    
    editorTabs.appendChild(tab);
  });
}

function closeFile(filePath) {
  openFiles.delete(filePath);
  
  if (activeFile === filePath) {
    // Switch to another open file or show welcome screen
    const remainingFiles = Array.from(openFiles.keys());
    if (remainingFiles.length > 0) {
      switchToFile(remainingFiles[0]);
    } else {
      activeFile = null;
      codeEditor.classList.add('hidden');
      welcomeScreen.style.display = 'flex';
      saveFileBtn.disabled = true;
    }
  }
  
  renderTabs();
}

async function saveCurrentFile() {
  if (!activeFile) return;
  
  try {
    updateStatus('Saving...');
    const content = codeEditor.value;
    await window.electronAPI.saveFile(activeFile, content);
    openFiles.set(activeFile, content);
    updateStatus('File saved');
    renderTabs(); // Update tab to remove modified indicator
  } catch (err) {
    updateStatus('Error saving file: ' + err.message);
    console.error(err);
  }
}

function markTabAsModified(filePath) {
  // TODO: Add visual indicator for modified files (e.g., dot before filename)
}

function updateStatus(message) {
  statusText.textContent = message;
}

function renderCodeTree() {
  codeTree.innerHTML = '';
  
  if (!atlasData || !atlasData.code_structure) {
    const placeholder = document.createElement('div');
    placeholder.style.padding = '20px';
    placeholder.style.color = '#999';
    placeholder.textContent = 'No code structure available';
    codeTree.appendChild(placeholder);
    return;
  }
  
  const codeStructure = atlasData.code_structure;
  
  // Render root module (main.py) if it exists
  if (codeStructure.root_module) {
    renderCodeModule(codeStructure.root_module, codeTree, 0, true);
  }
  
  // Render packages
  if (codeStructure.packages) {
    codeStructure.packages.forEach(pkg => {
      renderCodePackage(pkg, codeTree, 0);
    });
  }
}

function renderCodePackage(pkg, parentElement, depth) {
  const wrapper = document.createElement('div');
  
  // Package header
  const pkgItem = document.createElement('div');
  pkgItem.className = 'tree-item directory';
  pkgItem.style.paddingLeft = (depth * 16 + 8) + 'px';
  
  const hasModules = pkg.modules && pkg.modules.filter(m => 
    m.name !== '__init__' || m.classes.length > 0 || m.functions.length > 0
  ).length > 0;
  
  // Create expand icon
  const expandSpan = document.createElement('span');
  expandSpan.className = 'tree-expand';
  if (hasModules) {
    expandSpan.textContent = '▶';
  }
  
  // Create icon
  const iconSpan = document.createElement('span');
  iconSpan.className = 'tree-icon';
  iconSpan.textContent = '📦';
  
  // Create name
  const nameText = document.createTextNode(pkg.name);
  
  pkgItem.appendChild(expandSpan);
  pkgItem.appendChild(iconSpan);
  pkgItem.appendChild(nameText);
  
  wrapper.appendChild(pkgItem);
  
  // Create children container
  if (hasModules) {
    const childrenDiv = document.createElement('div');
    childrenDiv.className = 'tree-children'; // Start collapsed
    
    pkg.modules.forEach(module => {
      // Skip __init__.py if it has no content
      if (module.name === '__init__' && module.classes.length === 0 && module.functions.length === 0) {
        return;
      }
      renderCodeModule(module, childrenDiv, depth + 1);
    });
    
    wrapper.appendChild(childrenDiv);
    
    // Add toggle functionality - click anywhere on the item
    pkgItem.addEventListener('click', (e) => {
      e.stopPropagation();
      if (childrenDiv.classList.contains('expanded')) {
        childrenDiv.classList.remove('expanded');
        expandSpan.textContent = '▶';
      } else {
        childrenDiv.classList.add('expanded');
        expandSpan.textContent = '▼';
      }
    });
  }
  
  parentElement.appendChild(wrapper);
}

function renderCodeModule(module, parentElement, depth, isRoot = false) {
  const wrapper = document.createElement('div');
  
  // Module header
  const moduleItem = document.createElement('div');
  moduleItem.className = 'tree-item';
  moduleItem.style.paddingLeft = (depth * 16 + 8) + 'px';
  
  const hasChildren = (module.classes && module.classes.length > 0) || 
                      (module.functions && module.functions.length > 0);
  
  // Create expand icon
  const expandSpan = document.createElement('span');
  expandSpan.className = 'tree-expand';
  if (hasChildren) {
    expandSpan.textContent = '▶';
  }
  
  // Create icon
  const iconSpan = document.createElement('span');
  iconSpan.className = 'tree-icon';
  iconSpan.textContent = isRoot ? '📄' : '📘';
  
  // Create name
  const nameText = document.createTextNode(module.name);
  
  moduleItem.appendChild(expandSpan);
  moduleItem.appendChild(iconSpan);
  moduleItem.appendChild(nameText);
  
  wrapper.appendChild(moduleItem);
  
  // Create children container
  if (hasChildren) {
    const childrenDiv = document.createElement('div');
    childrenDiv.className = 'tree-children'; // Start collapsed
    
    // Render classes
    if (module.classes) {
      module.classes.forEach(cls => {
        renderCodeClass(cls, module.file, childrenDiv, depth + 1);
      });
    }
    
    // Render functions
    if (module.functions) {
      module.functions.forEach(func => {
        renderCodeFunction(func, module.file, childrenDiv, depth + 1);
      });
    }
    
    wrapper.appendChild(childrenDiv);
    
    // Click handler for module item
    moduleItem.addEventListener('click', (e) => {
      e.stopPropagation();
      
      // If has children, toggle expand/collapse
      if (hasChildren) {
        if (childrenDiv.classList.contains('expanded')) {
          childrenDiv.classList.remove('expanded');
          expandSpan.textContent = '▶';
        } else {
          childrenDiv.classList.add('expanded');
          expandSpan.textContent = '▼';
        }
      } else {
        // If no children, open the file
        const relativePath = getRelativePathFromFile(module.file);
        openFile(relativePath);
        
        document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('selected'));
        moduleItem.classList.add('selected');
      }
    });
  } else {
    // No children, just add click to open file
    moduleItem.addEventListener('click', (e) => {
      e.stopPropagation();
      const relativePath = getRelativePathFromFile(module.file);
      openFile(relativePath);
      
      document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('selected'));
      moduleItem.classList.add('selected');
    });
  }
  
  parentElement.appendChild(wrapper);
}

function renderCodeClass(cls, filePath, parentElement, depth) {
  const wrapper = document.createElement('div');
  
  const classItem = document.createElement('div');
  classItem.className = 'tree-item';
  classItem.style.paddingLeft = (depth * 16 + 8) + 'px';
  
  const hasMethods = cls.methods && cls.methods.length > 0;
  
  // Create expand icon
  const expandSpan = document.createElement('span');
  expandSpan.className = 'tree-expand';
  if (hasMethods) {
    expandSpan.textContent = '▶';
  }
  
  // Create icon
  const iconSpan = document.createElement('span');
  iconSpan.className = 'tree-icon';
  iconSpan.textContent = cls.type === 'enum' ? '🔢' : '🔷';
  
  // Create name with inheritance
  let displayName = cls.name;
  if (cls.inherits_from && cls.inherits_from.length > 0) {
    displayName += ` → ${cls.inherits_from.join(', ')}`;
  }
  const nameText = document.createTextNode(displayName);
  
  classItem.appendChild(expandSpan);
  classItem.appendChild(iconSpan);
  classItem.appendChild(nameText);
  
  wrapper.appendChild(classItem);
  
  // Render methods
  if (hasMethods) {
    const childrenDiv = document.createElement('div');
    childrenDiv.className = 'tree-children'; // Start collapsed
    
    cls.methods.forEach(method => {
      renderCodeMethod(method, filePath, childrenDiv, depth + 1);
    });
    
    wrapper.appendChild(childrenDiv);
    
    // Click handler for class item
    classItem.addEventListener('click', (e) => {
      e.stopPropagation();
      
      // If has methods, toggle expand/collapse
      if (hasMethods) {
        if (childrenDiv.classList.contains('expanded')) {
          childrenDiv.classList.remove('expanded');
          expandSpan.textContent = '▶';
        } else {
          childrenDiv.classList.add('expanded');
          expandSpan.textContent = '▼';
        }
      } else {
        // If no methods, open the file
        const relativePath = getRelativePathFromFile(filePath);
        openFile(relativePath);
        
        document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('selected'));
        classItem.classList.add('selected');
      }
    });
  } else {
    // No methods, just add click to open file
    classItem.addEventListener('click', (e) => {
      e.stopPropagation();
      const relativePath = getRelativePathFromFile(filePath);
      openFile(relativePath);
      
      document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('selected'));
      classItem.classList.add('selected');
    });
  }
  
  parentElement.appendChild(wrapper);
}

function renderCodeFunction(func, filePath, parentElement, depth) {
  const funcItem = document.createElement('div');
  funcItem.className = 'tree-item';
  funcItem.style.paddingLeft = (depth * 16 + 8) + 'px';
  
  // Create expand placeholder
  const expandSpan = document.createElement('span');
  expandSpan.className = 'tree-expand';
  
  // Create icon
  const iconSpan = document.createElement('span');
  iconSpan.className = 'tree-icon';
  iconSpan.textContent = '⚡';
  
  // Create name
  const nameText = document.createTextNode(`${func.name}()`);
  
  funcItem.appendChild(expandSpan);
  funcItem.appendChild(iconSpan);
  funcItem.appendChild(nameText);
  
  funcItem.addEventListener('click', (e) => {
    e.stopPropagation();
    const relativePath = getRelativePathFromFile(filePath);
    openFile(relativePath);
    
    document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('selected'));
    funcItem.classList.add('selected');
  });
  
  parentElement.appendChild(funcItem);
}

function renderCodeMethod(method, filePath, parentElement, depth) {
  const methodItem = document.createElement('div');
  methodItem.className = 'tree-item';
  methodItem.style.paddingLeft = (depth * 16 + 8) + 'px';
  
  // Create expand placeholder
  const expandSpan = document.createElement('span');
  expandSpan.className = 'tree-expand';
  
  // Create icon
  const iconSpan = document.createElement('span');
  iconSpan.className = 'tree-icon';
  iconSpan.textContent = '🔹';
  
  // Create name
  const nameText = document.createTextNode(`${method}()`);
  
  methodItem.appendChild(expandSpan);
  methodItem.appendChild(iconSpan);
  methodItem.appendChild(nameText);
  
  methodItem.addEventListener('click', (e) => {
    e.stopPropagation();
    const relativePath = getRelativePathFromFile(filePath);
    openFile(relativePath);
    
    document.querySelectorAll('.tree-item').forEach(el => el.classList.remove('selected'));
    methodItem.classList.add('selected');
  });
  
  parentElement.appendChild(methodItem);
}

function getRelativePathFromFile(filePath) {
  // filePath is already relative (e.g., "models/user.py")
  return filePath;
}