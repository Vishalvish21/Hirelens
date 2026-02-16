 // Minimal JavaScript for basic functionality
        document.addEventListener('DOMContentLoaded', function() {
            // Simple form validation
            const form = document.getElementById('portfolio-form');
            
            form.addEventListener('submit', function(e) {
                const title = document.getElementById('title').value;
                const category = document.getElementById('category').value;
                
                if (!title || !category) {
                    e.preventDefault();
                    alert('Please fill in all required fields');
                    return false;
                }
                
                // In a real application, you would send the form data to the server here
                alert('Portfolio item added successfully!');
            });
            
            // File input styling
            const fileInput = document.getElementById('file-input');
            const uploadArea = document.querySelector('.upload-area');
            
            fileInput.addEventListener('change', function() {
                if (this.files.length > 0) {
                    uploadArea.style.borderColor = 'var(--success)';
                    uploadArea.querySelector('h3').textContent = `${this.files.length} file(s) selected`;
                }
            });
        });