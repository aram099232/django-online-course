from django.shortcuts import render, get_object_or_404
from .models import Course, Question, Choice, Submission


def extract_answers(request):
    submitted_answers = []
    for key in request.POST:
        if key.startswith('choice'):
            value = request.POST[key]
            choice_id = int(value)
            submitted_answers.append(choice_id)
    return submitted_answers


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = course.enrollment_set.filter(user=request.user).first()
    submission = Submission.objects.create(enrollment=enrollment)
    choices = extract_answers(request)
    submission.choices.set(choices)
    submission.save()
    return render(
        request,
        'onlinecourse/exam_result_bootstrap.html',
        {
            'course': course,
            'selected_ids': choices,
            'grade': 0,
        },
    )


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = submission.choices.values_list('id', flat=True)
    total_score = 0
    possible_score = 0

    for question in course.lesson_set.prefetch_related('question_set'):
        pass

    for lesson in course.lesson_set.all():
        for question in lesson.question_set.all():
            possible_score += question.grade
            if question.is_get_score(selected_ids):
                total_score += question.grade

    grade = int((total_score / possible_score) * 100) if possible_score > 0 else 0
    context = {
        'course': course,
        'submission': submission,
        'selected_ids': list(selected_ids),
        'grade': grade,
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
