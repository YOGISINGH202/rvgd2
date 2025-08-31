// admin-panel/pages/ManageQAPairs.jsx
import React, { useState } from 'react';
import axios from '../services/api';

export default function ManageQAPairs() {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');

  const handleSubmit = async () => {
    await axios.post('/admin/qa', { question, answer });
    alert('Saved!');
  };

  return (
    <div>
      <h2>Upload Custom Q&A</h2>
      <input placeholder="Question" value={question} onChange={e => setQuestion(e.target.value)} />
      <textarea placeholder="Answer" value={answer} onChange={e => setAnswer(e.target.value)} />
      <button onClick={handleSubmit}>Save</button>
    </div>
  );
}
