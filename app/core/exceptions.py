class ProjectNotFoundError(Exception):
    pass

class UserNotFoundError(Exception):
    pass

class ForbiddenError(Exception):
    pass

class MemberAlreadyExistError(Exception):
    pass

class MemberNotExistError(Exception):
    pass

class PasswordWrongError(Exception):
    pass

class TaskAlreadyExistError(Exception):
    pass

class TaskAlreadySelectedError(Exception):
    pass

class TaskNotFoundError(Exception):
    pass

class PromotedError(Exception):
    pass

class DemotedError(Exception):
    pass

class SameOwnerError(Exception):
    pass

class TaskCompletedError(Exception):
    pass

class NotProjectMemberError(Exception):
    pass

class UserOwnsProjectError(Exception):
    pass

class MemberHasTaskError(Exception):
    pass