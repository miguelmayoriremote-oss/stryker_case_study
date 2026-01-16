'use client';

import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, X, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import { uploadDocument } from '@/lib/api';

interface FileUploadProps {
  onUploadComplete: (data: any) => void;
  onUploadStart?: () => void;
}

interface UploadedFile {
  file: File;
  status: 'pending' | 'uploading' | 'success' | 'error';
  result?: any;
  error?: string;
}

export default function FileUpload({ onUploadComplete, onUploadStart }: FileUploadProps) {
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isUploading, setIsUploading] = useState(false);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const newFiles: UploadedFile[] = acceptedFiles.map(file => ({
      file,
      status: 'pending' as const,
    }));
    
    setFiles(prev => [...prev, ...newFiles]);
    
    // Process files one by one
    for (let i = 0; i < newFiles.length; i++) {
      const fileEntry = newFiles[i];
      
      setFiles(prev => prev.map(f => 
        f.file === fileEntry.file ? { ...f, status: 'uploading' } : f
      ));
      
      setIsUploading(true);
      onUploadStart?.();
      
      try {
        const result = await uploadDocument(fileEntry.file);
        
        setFiles(prev => prev.map(f => 
          f.file === fileEntry.file ? { ...f, status: 'success', result } : f
        ));
        
        onUploadComplete(result);
      } catch (error: any) {
        setFiles(prev => prev.map(f => 
          f.file === fileEntry.file ? { 
            ...f, 
            status: 'error', 
            error: error.response?.data?.error || error.message 
          } : f
        ));
      }
    }
    
    setIsUploading(false);
  }, [onUploadComplete, onUploadStart]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'],
      'application/pdf': ['.pdf'],
    },
    multiple: true,
  });

  const removeFile = (file: File) => {
    setFiles(prev => prev.filter(f => f.file !== file));
  };

  const clearCompleted = () => {
    setFiles(prev => prev.filter(f => f.status !== 'success'));
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="space-y-4">
      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={`
          border-2 border-dashed rounded-xl p-8 text-center cursor-pointer
          transition-all duration-200 ease-in-out
          ${isDragActive 
            ? 'border-primary-500 bg-primary-50' 
            : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
          }
          ${isUploading ? 'pointer-events-none opacity-60' : ''}
        `}
      >
        <input {...getInputProps()} />
        <div className="flex flex-col items-center space-y-3">
          <div className={`
            p-4 rounded-full 
            ${isDragActive ? 'bg-primary-100' : 'bg-gray-100'}
          `}>
            <Upload className={`w-8 h-8 ${isDragActive ? 'text-primary-600' : 'text-gray-500'}`} />
          </div>
          <div>
            <p className="text-lg font-medium text-gray-700">
              {isDragActive ? 'Drop your invoices here' : 'Drag & drop invoices here'}
            </p>
            <p className="text-sm text-gray-500 mt-1">
              or click to browse files
            </p>
          </div>
          <p className="text-xs text-gray-400">
            Supports: PNG, JPG, JPEG, GIF, BMP, TIFF, PDF (Max 16MB)
          </p>
        </div>
      </div>

      {/* File List */}
      {files.length > 0 && (
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <h4 className="text-sm font-medium text-gray-700">
              Uploaded Files ({files.length})
            </h4>
            {files.some(f => f.status === 'success') && (
              <button
                onClick={clearCompleted}
                className="text-xs text-gray-500 hover:text-gray-700"
              >
                Clear completed
              </button>
            )}
          </div>
          
          <div className="space-y-2 max-h-60 overflow-y-auto">
            {files.map((fileEntry, index) => (
              <div
                key={`${fileEntry.file.name}-${index}`}
                className={`
                  flex items-center justify-between p-3 rounded-lg border
                  ${fileEntry.status === 'success' ? 'bg-green-50 border-green-200' : ''}
                  ${fileEntry.status === 'error' ? 'bg-red-50 border-red-200' : ''}
                  ${fileEntry.status === 'uploading' ? 'bg-blue-50 border-blue-200' : ''}
                  ${fileEntry.status === 'pending' ? 'bg-gray-50 border-gray-200' : ''}
                `}
              >
                <div className="flex items-center space-x-3">
                  <FileText className="w-5 h-5 text-gray-500" />
                  <div>
                    <p className="text-sm font-medium text-gray-700 truncate max-w-xs">
                      {fileEntry.file.name}
                    </p>
                    <p className="text-xs text-gray-500">
                      {formatFileSize(fileEntry.file.size)}
                    </p>
                  </div>
                </div>
                
                <div className="flex items-center space-x-2">
                  {fileEntry.status === 'uploading' && (
                    <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
                  )}
                  {fileEntry.status === 'success' && (
                    <CheckCircle className="w-5 h-5 text-green-500" />
                  )}
                  {fileEntry.status === 'error' && (
                    <div className="flex items-center space-x-2">
                      <AlertCircle className="w-5 h-5 text-red-500" />
                      <span className="text-xs text-red-600 max-w-32 truncate">
                        {fileEntry.error}
                      </span>
                    </div>
                  )}
                  {fileEntry.status !== 'uploading' && (
                    <button
                      onClick={() => removeFile(fileEntry.file)}
                      className="p-1 hover:bg-gray-200 rounded"
                    >
                      <X className="w-4 h-4 text-gray-500" />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
